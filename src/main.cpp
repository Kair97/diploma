// spbench - experimental driver.
//   spbench test                                         correctness cross-checks on random instances
//   spbench info <graph>                                 basic statistics
//   spbench sssp <graph> <sources> <seed> [algo,algo..]  single-source running times
//   spbench subtree <graph> <sources> <seed>             exact size distribution of the region affected by a tree-link failure
//   spbench queue <graph> <sources> <seed>               peak queue size and decrease-key count of Dijkstra
//   spbench p2p  <graph> <pairs> <seed> <landmarks> [rank|random] [CH time limit, s]
//                                                        point-to-point queries (random pairs or Dijkstra rank)
//   spbench dyn  <graph> <sources> <events> <seed>       dynamic SPT vs recomputation (three event types)
//   spbench dyn2 <graph> <sources> <events> <seed>       many failures of random tree links per root
// Output is CSV on stdout; the first column is the record type.
#include <chrono>
#include <functional>
#include <iostream>
#include <map>
#include <memory>

#include "graph.hpp"
#include "heaps.hpp"
#include "sssp.hpp"
#include "p2p.hpp"
#include "dynamic.hpp"

using namespace sp;
using Clock = std::chrono::steady_clock;
static double ms_since(Clock::time_point t0) { return std::chrono::duration<double, std::milli>(Clock::now() - t0).count(); }

using SsspFn = std::function<void(const Graph&, NodeId, std::vector<Dist>&, Stats&)>;
static std::vector<std::pair<std::string, SsspFn>> sssp_algos() {
    return {
        {"dijkstra_binary", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<DaryHeap<2>>(g, s, d, st); }},
        {"dijkstra_4ary", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<DaryHeap<4>>(g, s, d, st); }},
        {"dijkstra_8ary", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<DaryHeap<8>>(g, s, d, st); }},
        {"dijkstra_pairing", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<PairingHeap>(g, s, d, st); }},
        {"dijkstra_lazy", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<LazyBinaryHeap>(g, s, d, st); }},
        {"dijkstra_radix", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dijkstra<RadixHeap>(g, s, d, st); }},
        {"dial", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { dial(g, s, d, st); }},
        {"spfa", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { spfa(g, s, d, st, false); }},
        {"spfa_slf", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { spfa(g, s, d, st, true); }},
        {"bellman_ford", [](const Graph& g, NodeId s, std::vector<Dist>& d, Stats& st) { bellman_ford(g, s, d, st); }},
    };
}

static uint64_t checksum(const std::vector<Dist>& d) {
    uint64_t h = 1469598103934665603ull;
    for (Dist x : d) h = (h ^ x) * 1099511628211ull;
    return h;
}

// ------------------------------------------------------------------ test
static int run_tests() {
    int fails = 0, checks = 0;
    std::vector<std::string> specs = {"gnm,300,900,100,1",   "gnm,2000,5000,1000,2", "grid,40,30,50,3", "ba,1500,3,20,4",
                                      "rgg,2000,8,5",        "gnm,500,4000,1,6",     "grid,1,200,9,7",  "ba,800,2,100000,8",
                                      "rgg,5000,6,9",        "gnm,3000,6000,65000,10"};
    std::vector<std::pair<std::string, Graph>> cases;
    for (const std::string& sp : specs) cases.push_back({sp, make_graph(sp)});
    for (uint64_t seed : {11, 12}) {  // the model allows zero-weight links: random graphs with weights 0..3
        Graph base = gen_gnm(3000, 9000, 4, seed);
        std::vector<Edge> e;
        for (NodeId v = 0; v < base.n; ++v)
            for (uint32_t i = base.first[v]; i < base.first[v + 1]; ++i)
                if (v < base.arcs[i].to) e.push_back({v, base.arcs[i].to, base.arcs[i].w - 1});
        Graph z = largest_component(Graph::from_undirected(base.n, e));
        z.name = "zero-weight gnm";
        cases.push_back({"zero-weight gnm, seed " + std::to_string(seed), z});
    }
    for (auto& [spec, g] : cases) {
        std::mt19937_64 rng(12345);
        // SSSP: everything against Bellman-Ford
        for (int rep = 0; rep < 3; ++rep) {
            NodeId s = NodeId(rng() % g.n);
            std::vector<Dist> ref, d;
            Stats st;
            bellman_ford(g, s, ref, st);
            for (auto& [name, fn] : sssp_algos()) {
                fn(g, s, d, st);
                ++checks;
                if (d != ref) ++fails, std::printf("FAIL sssp %s on %s\n", name.c_str(), spec.c_str());
            }
        }
        // point-to-point
        ALT alt;
        alt.build(g, 8, 7);
        CH ch;
        ch.build(g);
        Search A(g.n), B(g.n);
        for (int rep = 0; rep < 300; ++rep) {
            NodeId s = NodeId(rng() % g.n), t = NodeId(rng() % g.n);
            Stats st;
            Dist ref = p2p_dijkstra(g, s, t, A, st);
            std::vector<std::pair<const char*, Dist>> got = {
                {"bidirectional", p2p_bidirectional(g, g, s, t, A, B, st)},
                {"alt", alt.query(g, s, t, A, st)},
                {"ch", ch.query(s, t, A, B, st, true)},
                {"ch_nostall", ch.query(s, t, A, B, st, false)},
            };
            if (g.has_coords() && spec.rfind("rgg", 0) == 0) got.push_back({"astar_euclid", p2p_astar(g, s, t, A, st, EuclidBound{g, t})});
            for (auto& [name, val] : got) {
                ++checks;
                if (val != ref) ++fails, std::printf("FAIL p2p %s on %s (%u->%u): %llu vs %llu\n", name, spec.c_str(), s, t,
                                                     (unsigned long long)val, (unsigned long long)ref);
            }
        }
        // dynamic SPT against recomputation
        NodeId src = NodeId(rng() % g.n);
        DynamicSPT dyn(g, src), ref(g, src);
        for (int rep = 0; rep < 400; ++rep) {
            uint32_t a = uint32_t(rng() % g.m());
            Weight old = dyn.g.arcs[a].w;
            Weight nw;
            switch (rng() % 4) {
                case 0: nw = DynamicSPT::DOWN; break;
                case 1: nw = old == DynamicSPT::DOWN ? Weight(1 + rng() % 100) : Weight(std::min<uint64_t>(4000000000ull, uint64_t(old) * 3)); break;
                case 2: nw = old == DynamicSPT::DOWN ? Weight(1 + rng() % 100) : std::max<Weight>(1, old / 2); break;
                default: nw = Weight(1 + rng() % 1000);
            }
            dyn.set_link_weight(a, nw);
            ref.g.arcs[a].w = nw;
            ref.g.arcs[ref.twin[a]].w = nw;
            ref.recompute();
            ++checks;
            if (dyn.dist != ref.dist) {
                ++fails;
                std::printf("FAIL dynamic on %s at event %d\n", spec.c_str(), rep);
                break;
            }
            // the parent pointers must describe a valid shortest path tree
            bool ok = true;
            for (NodeId v = 0; v < g.n && ok; ++v) {
                if (v == src || dyn.dist[v] == INF) continue;
                NodeId p = dyn.parent[v];
                ok = false;
                if (p == NONE) break;
                for (uint32_t i = dyn.g.first[p]; i < dyn.g.first[p + 1]; ++i)
                    if (dyn.g.arcs[i].to == v && dyn.g.arcs[i].w != DynamicSPT::DOWN && dyn.dist[p] + dyn.g.arcs[i].w == dyn.dist[v]) ok = true;
            }
            ++checks;
            if (!ok) {
                ++fails;
                std::printf("FAIL dynamic tree on %s at event %d\n", spec.c_str(), rep);
                break;
            }
        }
        std::printf("tested %-28s n=%u m=%zu\n", spec.c_str(), g.n, g.m());
    }
    std::printf("%d checks, %d failures\n", checks, fails);
    return fails ? 1 : 0;
}

// ------------------------------------------------------------------ info
static void run_info(const Graph& g) {
    uint32_t maxdeg = 0;
    Weight minw = 0xFFFFFFFFu, maxw = 0;
    for (NodeId v = 0; v < g.n; ++v) maxdeg = std::max(maxdeg, g.deg(v));
    for (const Arc& a : g.arcs) minw = std::min(minw, a.w), maxw = std::max(maxw, a.w);
    // hop and weighted eccentricity of a few vertices as a diameter estimate (double sweep)
    std::vector<Dist> d;
    Stats st;
    NodeId s = 0;
    Dist ecc = 0;
    uint64_t hops = 0;
    for (int it = 0; it < 4; ++it) {
        dijkstra<DaryHeap<4>>(g, s, d, st);
        for (NodeId v = 0; v < g.n; ++v)
            if (d[v] != INF && d[v] > ecc) ecc = d[v], s = v;
    }
    {  // BFS hops from the far vertex
        std::vector<uint32_t> h(g.n, 0xFFFFFFFFu);
        std::vector<NodeId> q{s};
        h[s] = 0;
        for (size_t k = 0; k < q.size(); ++k)
            for (uint32_t i = g.first[q[k]]; i < g.first[q[k] + 1]; ++i)
                if (h[g.arcs[i].to] == 0xFFFFFFFFu) h[g.arcs[i].to] = h[q[k]] + 1, q.push_back(g.arcs[i].to), hops = h[g.arcs[i].to];
    }
    std::printf("I,%s,%u,%zu,%.3f,%u,%u,%u,%llu,%llu,%d\n", g.name.c_str(), g.n, g.m(), double(g.m()) / g.n, maxdeg, minw, maxw,
                (unsigned long long)ecc, (unsigned long long)hops, int(g.is_symmetric()));
}

// ------------------------------------------------------------------ sssp
static void run_sssp(const Graph& g, int sources, uint64_t seed, const std::string& filter) {
    std::mt19937_64 rng(seed);
    std::vector<NodeId> src;
    for (int i = 0; i < sources; ++i) src.push_back(NodeId(rng() % g.n));
    auto want = split(filter, '+');
    std::vector<Dist> d;
    std::map<NodeId, uint64_t> ref;
    for (auto& [name, fn] : sssp_algos()) {
        if (!filter.empty() && std::find(want.begin(), want.end(), name) == want.end()) continue;
        for (NodeId s : src) {
            Stats st;
            auto t0 = Clock::now();
            fn(g, s, d, st);
            double ms = ms_since(t0);
            uint64_t cs = checksum(d);
            if (!ref.count(s)) ref[s] = cs;
            std::printf("S,%s,%u,%zu,%s,%u,%.4f,%llu,%llu,%llu,%d\n", g.name.c_str(), g.n, g.m(), name.c_str(), s, ms,
                        (unsigned long long)st.settled, (unsigned long long)st.relaxed, (unsigned long long)st.rounds, int(ref[s] == cs));
            std::fflush(stdout);
        }
    }
}

// ------------------------------------------------------------------ queue statistics
// Peak size of the priority queue and number of decrease-key operations of Dijkstra's algorithm.
static void run_queue(const Graph& g, int sources, uint64_t seed) {
    std::mt19937_64 rng(seed);
    for (int i = 0; i < sources; ++i) {
        NodeId s = NodeId(rng() % g.n);
        std::vector<Dist> dist(g.n, INF);
        DaryHeap<2> heap(g.n);
        size_t peak = 0;
        uint64_t decrease = 0;
        dist[s] = 0;
        heap.update(s, 0);
        while (!heap.empty()) {
            peak = std::max(peak, heap.size());
            HeapItem top = heap.pop();
            for (uint32_t k = g.first[top.id]; k < g.first[top.id + 1]; ++k) {
                const Arc& a = g.arcs[k];
                if (top.key + a.w < dist[a.to]) {
                    if (dist[a.to] != INF) ++decrease;
                    dist[a.to] = top.key + a.w;
                    heap.update(a.to, dist[a.to]);
                }
            }
        }
        std::printf("F,%s,%u,%zu,%u,%zu,%llu\n", g.name.c_str(), g.n, g.m(), s, peak, (unsigned long long)decrease);
    }
}

// ------------------------------------------------------------------ subtree statistics
// Exact distribution of the size of the region affected by the failure of a tree link: for every tree edge
// (parent[v], v) this is the size of the subtree of v. Also reports the mean hop depth, which must be equal to
// the mean subtree size (every vertex is counted once for each edge of its tree path).
static void run_subtree(const Graph& g, int sources, uint64_t seed) {
    std::mt19937_64 rng(seed);
    for (int si = 0; si < sources; ++si) {
        NodeId s = NodeId(rng() % g.n);
        std::vector<Dist> dist(g.n, INF);
        std::vector<NodeId> parent(g.n, NONE), order;
        DaryHeap<4> heap(g.n);
        dist[s] = 0;
        heap.update(s, 0);
        while (!heap.empty()) {
            HeapItem top = heap.pop();
            order.push_back(top.id);
            for (uint32_t k = g.first[top.id]; k < g.first[top.id + 1]; ++k) {
                const Arc& a = g.arcs[k];
                if (top.key + a.w < dist[a.to]) dist[a.to] = top.key + a.w, parent[a.to] = top.id, heap.update(a.to, dist[a.to]);
            }
        }
        std::vector<uint32_t> depth(g.n, 0), size(g.n, 1);
        long double depth_sum = 0, size_sum = 0;
        for (size_t i = 1; i < order.size(); ++i) depth[order[i]] = depth[parent[order[i]]] + 1, depth_sum += depth[order[i]];
        for (size_t i = order.size() - 1; i > 0; --i) size[parent[order[i]]] += size[order[i]];
        std::vector<uint32_t> sub;
        sub.reserve(order.size());
        for (size_t i = 1; i < order.size(); ++i) sub.push_back(size[order[i]]), size_sum += size[order[i]];
        std::sort(sub.begin(), sub.end());
        auto q = [&](double p) { return sub[std::min(sub.size() - 1, size_t(p * (sub.size() - 1) + 0.5))]; };
        const double edges = double(sub.size());
        std::printf("T,%s,%u,%zu,%.4f,%.4f,%u,%u,%u,%u,%u\n", g.name.c_str(), s, order.size(), double(depth_sum / edges), double(size_sum / edges),
                    q(0.5), q(0.9), q(0.99), q(0.999), sub.back());
    }
}

// ------------------------------------------------------------------ p2p
static void run_p2p(const Graph& g, int count, uint64_t seed, uint32_t landmarks, bool by_rank, double ch_limit) {
    if (!g.is_symmetric()) throw std::runtime_error("p2p benchmark needs an undirected graph");
    std::mt19937_64 rng(seed);
    ALT alt;
    alt.build(g, landmarks, seed + 1);
    std::printf("P,%s,alt%u,%.4f,%zu,0\n", g.name.c_str(), landmarks, alt.preprocessing_seconds, alt.bytes());
    std::fflush(stdout);
    CH ch;
    if (ch.build(g, ch_limit))
        std::printf("P,%s,ch,%.4f,%zu,%llu\n", g.name.c_str(), ch.preprocessing_seconds, ch.bytes(), (unsigned long long)ch.shortcuts);
    else  // not finished: report the number of vertices contracted so far instead of the index size
        std::printf("P,%s,ch_timeout,%.4f,%u,%llu,%u\n", g.name.c_str(), ch.preprocessing_seconds, ch.contracted_before_abort,
                    (unsigned long long)ch.shortcuts, ch.initial_priorities_done);
    std::fflush(stdout);

    struct Query {
        NodeId s, t;
        int rank;
    };
    std::vector<Query> queries;
    if (!by_rank) {
        for (int i = 0; i < count; ++i) queries.push_back({NodeId(rng() % g.n), NodeId(rng() % g.n), 0});
    } else {  // Dijkstra rank methodology: target = the 2^r-th vertex settled from s
        for (int i = 0; i < count; ++i) {
            NodeId s = NodeId(rng() % g.n);
            DaryHeap<4> heap(g.n);
            std::vector<Dist> d(g.n, INF);
            d[s] = 0;
            heap.update(s, 0);
            uint64_t settled = 0;
            int r = 6;
            while (!heap.empty()) {
                HeapItem top = heap.pop();
                if (++settled == (1ull << r)) queries.push_back({s, top.id, r}), ++r;
                for (uint32_t k = g.first[top.id]; k < g.first[top.id + 1]; ++k) {
                    const Arc& a = g.arcs[k];
                    if (top.key + a.w < d[a.to]) d[a.to] = top.key + a.w, heap.update(a.to, d[a.to]);
                }
            }
        }
    }
    Search A(g.n), B(g.n);
    const bool euclid = g.has_coords() && g.name.rfind("rgg", 0) == 0;
    std::vector<std::pair<std::string, std::function<Dist(NodeId, NodeId, Stats&)>>> algos = {
        {"dijkstra", [&](NodeId s, NodeId t, Stats& st) { return p2p_dijkstra(g, s, t, A, st); }},
        {"bidirectional", [&](NodeId s, NodeId t, Stats& st) { return p2p_bidirectional(g, g, s, t, A, B, st); }},
        {"alt", [&](NodeId s, NodeId t, Stats& st) { return alt.query(g, s, t, A, st); }},
        {"ch", [&](NodeId s, NodeId t, Stats& st) { return ch.query(s, t, A, B, st, true); }},
        {"ch_nostall", [&](NodeId s, NodeId t, Stats& st) { return ch.query(s, t, A, B, st, false); }},
    };
    if (!ch.finished) algos.resize(3);
    if (euclid) algos.push_back({"astar_euclid", [&](NodeId s, NodeId t, Stats& st) { return p2p_astar(g, s, t, A, st, EuclidBound{g, t}); }});
    std::vector<Dist> ref(queries.size());
    for (size_t ai = 0; ai < algos.size(); ++ai) {
        for (size_t qi = 0; qi < queries.size(); ++qi) {
            const Query& q = queries[qi];
            Stats st;
            Dist d = 0;
            double us = 1e300;
            for (int rep = 0; rep < 3; ++rep) {  // best of three: suppresses interference from other processes
                st.clear();
                auto t0 = Clock::now();
                d = algos[ai].second(q.s, q.t, st);
                us = std::min(us, ms_since(t0) * 1000.0);
            }
            if (ai == 0) ref[qi] = d;
            std::printf("Q,%s,%s,%d,%u,%u,%llu,%.3f,%llu,%llu,%d\n", g.name.c_str(), algos[ai].first.c_str(), q.rank, q.s, q.t,
                        (unsigned long long)d, us, (unsigned long long)st.settled, (unsigned long long)st.relaxed, int(d == ref[qi]));
        }
        std::fflush(stdout);
    }
}

// ------------------------------------------------------------------ dyn
static void run_dyn(const Graph& g, int sources, int events, uint64_t seed) {
    std::mt19937_64 rng(seed);
    for (int si = 0; si < sources; ++si) {
        NodeId s = NodeId(rng() % g.n);
        DynamicSPT dyn(g, s), ref(g, s);
        auto apply = [&](const char* kind, const char* phase, uint32_t a, Weight nw) {
            auto t0 = Clock::now();
            dyn.set_link_weight(a, nw);
            double inc_us = ms_since(t0) * 1000.0;
            uint64_t affected = dyn.last_affected;
            ref.g.arcs[a].w = nw;
            ref.g.arcs[ref.twin[a]].w = nw;
            t0 = Clock::now();
            ref.recompute();
            double full_us = ms_since(t0) * 1000.0;
            std::printf("D,%s,%u,%s,%s,%.3f,%.3f,%llu,%d\n", g.name.c_str(), s, kind, phase, inc_us, full_us, (unsigned long long)affected,
                        int(dyn.dist == ref.dist));
        };
        auto random_tree_arc = [&]() {  // arc (parent[v], v) of a random non-root vertex
            for (;;) {
                NodeId v = NodeId(rng() % g.n);
                if (v == s || dyn.parent[v] == NONE) continue;
                for (uint32_t i = dyn.g.first[v]; i < dyn.g.first[v + 1]; ++i)
                    if (dyn.g.arcs[i].to == dyn.parent[v]) return i;
            }
        };
        for (int ev = 0; ev < events; ++ev) {
            {  // failure and recovery of a uniformly random link
                uint32_t a = uint32_t(rng() % g.m());
                Weight old = dyn.g.arcs[a].w;
                apply("random_link", "fail", a, DynamicSPT::DOWN);
                apply("random_link", "recover", a, old);
            }
            {  // failure and recovery of a link that currently carries traffic (tree link)
                uint32_t a = random_tree_arc();
                Weight old = dyn.g.arcs[a].w;
                apply("tree_link", "fail", a, DynamicSPT::DOWN);
                apply("tree_link", "recover", a, old);
            }
            {  // cost of a tree link doubles (congestion / re-weighting) and is restored
                uint32_t a = random_tree_arc();
                Weight old = dyn.g.arcs[a].w;
                apply("tree_cost", "increase", a, Weight(std::min<uint64_t>(4000000000ull, uint64_t(old) * 2)));
                apply("tree_cost", "decrease", a, old);
            }
        }
        std::fflush(stdout);
    }
}

// ------------------------------------------------------------------ dyn2: many tree-link failures per root
// For every root: the time of a full recomputation (5 runs), then `events` rounds of "close a uniformly random
// tree link, repair, reopen it, repair". Every 25th round both repairs are verified against a recomputation.
static void run_dyn2(const Graph& g, int sources, int events, uint64_t seed) {
    std::mt19937_64 rng(seed);
    for (int si = 0; si < sources; ++si) {
        NodeId s = NodeId(rng() % g.n);
        DynamicSPT dyn(g, s), ref(g, s);
        for (int r = 0; r < 5; ++r) {
            auto t0 = Clock::now();
            ref.recompute();
            std::printf("B,%s,%u,%.3f\n", g.name.c_str(), s, ms_since(t0) * 1000.0);
        }
        for (int ev = 0; ev < events; ++ev) {
            uint32_t a = 0;
            for (;;) {  // arc (v, parent[v]) of a random non-root vertex of the tree
                NodeId v = NodeId(rng() % g.n);
                if (v == s || dyn.parent[v] == NONE) continue;
                bool found = false;
                for (uint32_t i = dyn.g.first[v]; i < dyn.g.first[v + 1]; ++i)
                    if (dyn.g.arcs[i].to == dyn.parent[v]) { a = i; found = true; break; }
                if (found) break;
            }
            const Weight old = dyn.g.arcs[a].w;
            const bool check = ev % 25 == 0;
            bool ok = true;
            auto t0 = Clock::now();
            dyn.set_link_weight(a, DynamicSPT::DOWN);
            double fail_us = ms_since(t0) * 1000.0;
            uint64_t affected = dyn.last_affected;
            if (check) { ref.g.arcs[a].w = DynamicSPT::DOWN; ref.g.arcs[ref.twin[a]].w = DynamicSPT::DOWN; ref.recompute(); ok = ok && dyn.dist == ref.dist; }
            t0 = Clock::now();
            dyn.set_link_weight(a, old);
            double rec_us = ms_since(t0) * 1000.0;
            uint64_t affected2 = dyn.last_affected;
            if (check) { ref.g.arcs[a].w = old; ref.g.arcs[ref.twin[a]].w = old; ref.recompute(); ok = ok && dyn.dist == ref.dist; }
            std::printf("E,%s,%u,%llu,%.3f,%llu,%.3f,%d,%d\n", g.name.c_str(), s, (unsigned long long)affected, fail_us,
                        (unsigned long long)affected2, rec_us, int(check), int(ok));
        }
        std::fflush(stdout);
    }
}

int main(int argc, char** argv) {
    try {
        std::string cmd = argc > 1 ? argv[1] : "";
        if (cmd == "test") return run_tests();
        if (argc < 3) {
            std::fprintf(stderr, "usage: spbench test | info <g> | sssp <g> <sources> <seed> [algos] | p2p <g> <n> <seed> <landmarks> [rank] | dyn <g> <sources> <events> <seed>\n");
            return 2;
        }
        auto t0 = Clock::now();
        Graph g = make_graph(argv[2]);
        std::fprintf(stderr, "loaded %s: n=%u m=%zu in %.1f ms\n", g.name.c_str(), g.n, g.m(), ms_since(t0));
        auto arg = [&](int i, const char* def) { return std::string(argc > i ? argv[i] : def); };
        if (cmd == "info")
            run_info(g);
        else if (cmd == "sssp")
            run_sssp(g, std::stoi(arg(3, "10")), std::stoull(arg(4, "1")), arg(5, ""));
        else if (cmd == "subtree")
            run_subtree(g, std::stoi(arg(3, "10")), std::stoull(arg(4, "1")));
        else if (cmd == "queue")
            run_queue(g, std::stoi(arg(3, "10")), std::stoull(arg(4, "1")));
        else if (cmd == "p2p")
            run_p2p(g, std::stoi(arg(3, "1000")), std::stoull(arg(4, "1")), uint32_t(std::stoul(arg(5, "16"))), arg(6, "") == "rank", std::stod(arg(7, "0")));
        else if (cmd == "dyn2")
            run_dyn2(g, std::stoi(arg(3, "3")), std::stoi(arg(4, "1000")), std::stoull(arg(5, "1")));
        else if (cmd == "dyn")
            run_dyn(g, std::stoi(arg(3, "5")), std::stoi(arg(4, "100")), std::stoull(arg(5, "1")));
        else
            throw std::runtime_error("unknown command " + cmd);
        return 0;
    } catch (const std::exception& e) {
        std::fprintf(stderr, "error: %s\n", e.what());
        return 1;
    }
}
