// p2p.hpp - point-to-point shortest path queries:
//   Dijkstra with early termination, bidirectional Dijkstra, A* with a geometric bound,
//   ALT (A*, landmarks, triangle inequality) and contraction hierarchies (CH).
// ALT and CH are implemented for symmetric (undirected) networks.
#pragma once
#include <chrono>
#include <memory>

#include "heaps.hpp"

namespace sp {

// Search workspace that is reset in time proportional to the number of touched vertices.
struct Search {
    std::vector<Dist> dist;
    std::vector<NodeId> touched;
    DaryHeap<4> heap;
    explicit Search(NodeId n) : dist(n, INF), heap(n) {}
    void reset() {
        for (NodeId v : touched) dist[v] = INF;
        touched.clear();
        heap.clear();
    }
    void label(NodeId v, Dist d) {
        if (dist[v] == INF) touched.push_back(v);
        dist[v] = d;
    }
};

inline Dist p2p_dijkstra(const Graph& g, NodeId s, NodeId t, Search& S, Stats& st) {
    S.reset();
    S.label(s, 0);
    S.heap.update(s, 0);
    while (!S.heap.empty()) {
        HeapItem top = S.heap.pop();
        NodeId v = top.id;
        ++st.settled;
        if (v == t) return top.key;
        for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
            const Arc& a = g.arcs[i];
            Dist nd = top.key + a.w;
            ++st.relaxed;
            if (nd < S.dist[a.to]) {
                S.label(a.to, nd);
                S.heap.update(a.to, nd);
            }
        }
    }
    return INF;
}

// Bidirectional Dijkstra. gr must be the reverse graph (gr = g for symmetric networks).
// The search with the smaller queue minimum advances; it stops when topF + topB >= mu.
inline Dist p2p_bidirectional(const Graph& g, const Graph& gr, NodeId s, NodeId t, Search& F, Search& B, Stats& st) {
    F.reset();
    B.reset();
    if (s == t) return 0;
    F.label(s, 0);
    F.heap.update(s, 0);
    B.label(t, 0);
    B.heap.update(t, 0);
    Dist mu = INF;
    while (!F.heap.empty() && !B.heap.empty()) {
        if (F.heap.min_key() + B.heap.min_key() >= mu) break;
        bool fwd = F.heap.min_key() <= B.heap.min_key();
        Search& X = fwd ? F : B;
        Search& Y = fwd ? B : F;
        const Graph& h = fwd ? g : gr;
        HeapItem top = X.heap.pop();
        NodeId v = top.id;
        ++st.settled;
        for (uint32_t i = h.first[v], e = h.first[v + 1]; i < e; ++i) {
            const Arc& a = h.arcs[i];
            Dist nd = top.key + a.w;
            ++st.relaxed;
            if (nd < X.dist[a.to]) {
                X.label(a.to, nd);
                X.heap.update(a.to, nd);
            }
            if (Y.dist[a.to] != INF && nd + Y.dist[a.to] < mu) mu = nd + Y.dist[a.to];
        }
    }
    return mu;
}

// A* with a consistent lower bound h(v) on dist(v, t). Keys are g(v) + h(v).
template <class Heuristic>
Dist p2p_astar(const Graph& g, NodeId s, NodeId t, Search& S, Stats& st, Heuristic h) {
    S.reset();
    S.label(s, 0);
    S.heap.update(s, h(s));
    while (!S.heap.empty()) {
        NodeId v = S.heap.pop().id;
        ++st.settled;
        Dist dv = S.dist[v];
        if (v == t) return dv;
        for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
            const Arc& a = g.arcs[i];
            Dist nd = dv + a.w;
            ++st.relaxed;
            if (nd < S.dist[a.to]) {
                S.label(a.to, nd);
                S.heap.update(a.to, nd + h(a.to));
            }
        }
    }
    return INF;
}

// Geometric lower bound for graphs whose weights are at least the Euclidean length of the link.
struct EuclidBound {
    const Graph& g;
    NodeId t;
    Dist operator()(NodeId v) const { return Dist(std::floor(std::hypot(g.x[v] - g.x[t], g.y[v] - g.y[t]))); }
};

// ---------------------------------------------------------------- ALT

// A* with landmarks and the triangle inequality (Goldberg & Harrelson). For a landmark L and target t,
// |d(L,t) - d(L,v)| <= d(v,t) in an undirected network; the bound is the maximum over all landmarks.
class ALT {
   public:
    uint32_t k = 0;
    std::vector<uint32_t> lm_dist;  // lm_dist[v*k + i] = d(landmark_i, v)
    std::vector<NodeId> landmarks;
    double preprocessing_seconds = 0;

    // Farthest-point landmark selection: each new landmark maximises the distance to the chosen ones.
    void build(const Graph& g, uint32_t num_landmarks, uint64_t seed) {
        auto t0 = std::chrono::steady_clock::now();
        k = num_landmarks;
        lm_dist.assign(size_t(g.n) * k, 0);
        std::vector<Dist> d, mind(g.n, INF);
        std::mt19937_64 rng(seed);
        Stats st;
        sssp(g, NodeId(rng() % g.n), d, st);
        NodeId next = farthest(d);
        for (uint32_t i = 0; i < k; ++i) {
            landmarks.push_back(next);
            sssp(g, next, d, st);
            for (NodeId v = 0; v < g.n; ++v) {
                if (d[v] > 0xFFFFFFFFull) throw std::runtime_error("ALT: distance exceeds 32 bits");
                lm_dist[size_t(v) * k + i] = uint32_t(d[v]);
                mind[v] = std::min(mind[v], d[v]);
            }
            next = farthest(mind);
        }
        preprocessing_seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    }
    size_t bytes() const { return lm_dist.size() * sizeof(uint32_t); }

    Dist query(const Graph& g, NodeId s, NodeId t, Search& S, Stats& st) const {
        const uint32_t* lt = &lm_dist[size_t(t) * k];
        const uint32_t kk = k;
        const uint32_t* base = lm_dist.data();
        return p2p_astar(g, s, t, S, st, [=](NodeId v) {
            const uint32_t* lv = base + size_t(v) * kk;
            uint32_t best = 0;
            for (uint32_t i = 0; i < kk; ++i) {
                uint32_t diff = lv[i] > lt[i] ? lv[i] - lt[i] : lt[i] - lv[i];
                if (diff > best) best = diff;
            }
            return Dist(best);
        });
    }

   private:
    static NodeId farthest(const std::vector<Dist>& d) {
        NodeId best = 0;
        for (NodeId v = 1; v < d.size(); ++v)
            if (d[v] != INF && (d[best] == INF || d[v] > d[best])) best = v;
        return best;
    }
    static void sssp(const Graph& g, NodeId s, std::vector<Dist>& dist, Stats& st) {
        dist.assign(g.n, INF);
        DaryHeap<4> heap(g.n);
        dist[s] = 0;
        heap.update(s, 0);
        while (!heap.empty()) {
            HeapItem top = heap.pop();
            ++st.settled;
            for (uint32_t i = g.first[top.id], e = g.first[top.id + 1]; i < e; ++i) {
                const Arc& a = g.arcs[i];
                if (top.key + a.w < dist[a.to]) {
                    dist[a.to] = top.key + a.w;
                    heap.update(a.to, dist[a.to]);
                }
            }
        }
    }
};

// ---------------------------------------------------------------- contraction hierarchies

// Contraction hierarchies (Geisberger, Sanders, Schultes, Delling) for undirected networks.
// Vertices are contracted in order of a lazily updated priority
//     4 * (shortcuts added - degree) + 2 * (contracted neighbours) + level.
// A shortcut (u,w) is added when no witness path avoiding the contracted vertex is found by a local
// Dijkstra search limited to `witness_limit` settled vertices. Queries are bidirectional Dijkstra searches
// in the upward graph with stall-on-demand. Distances only (no path unpacking).
class CH {
   public:
    Graph up;  // upward graph: arcs v -> u with rank[u] > rank[v]
    std::vector<uint32_t> rank;
    uint64_t shortcuts = 0;
    double preprocessing_seconds = 0;
    uint32_t witness_limit_estimate = 64;   // settled-vertex limit of witness searches while estimating priorities
    uint32_t witness_limit_contract = 500;  // ... and while actually contracting a vertex
    bool finished = false;

    // Returns false if preprocessing did not finish within time_limit_seconds (0 = no limit).
    bool build(const Graph& g, double time_limit_seconds = 0) {
        auto t0 = std::chrono::steady_clock::now();
        const NodeId n = g.n;
        adj.assign(n, {});
        for (NodeId v = 0; v < n; ++v)
            for (uint32_t i = g.first[v]; i < g.first[v + 1]; ++i) adj[v].push_back({g.arcs[i].to, g.arcs[i].w});
        contracted.assign(n, 0);
        deleted_nb.assign(n, 0);
        level.assign(n, 0);
        rank.assign(n, 0);
        wdist.assign(n, INF);
        wheap.reset(new DaryHeap<4>(n));
        std::vector<int64_t> prio(n);
        LazyBinaryHeapSigned pq;
        has_deadline = time_limit_seconds > 0;
        timed_out = false;
        if (has_deadline) deadline = t0 + std::chrono::duration_cast<std::chrono::steady_clock::duration>(std::chrono::duration<double>(time_limit_seconds));
        for (NodeId v = 0; v < n; ++v) {
            prio[v] = priority(v, nullptr, witness_limit_estimate);
            pq.push(prio[v], v);
            if (timed_out || (has_deadline && (v & 63) == 0 && std::chrono::steady_clock::now() > deadline)) {
                preprocessing_seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
                contracted_before_abort = 0;   // the limit was reached while the initial priorities were being computed
                initial_priorities_done = v + 1;
                adj.clear();
                return false;
            }
        }
        initial_priorities_done = n;
        std::vector<Edge> up_edges;
        std::vector<Edge> sc;
        uint32_t order = 0;
        while (!pq.empty()) {
            auto [p, v] = pq.pop();
            if (contracted[v] || p != prio[v]) continue;  // stale entry
            sc.clear();
            int64_t np = timed_out ? 0 : priority(v, &sc, witness_limit_contract);
            // the limit is also checked inside priority(): one vertex of very high degree can take minutes
            if (timed_out || (has_deadline && (order & 255) == 0 && std::chrono::steady_clock::now() > deadline)) {
                preprocessing_seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
                contracted_before_abort = order;
                adj.clear();
                return false;
            }
            if (!pq.empty() && np > pq.top_key()) {  // lazy update: priority got worse, re-insert
                prio[v] = np;
                pq.push(np, v);
                continue;
            }
            // contract v
            rank[v] = order++;
            contracted[v] = 1;
            for (const Arc& a : adj[v]) {
                up_edges.push_back({v, a.to, a.w});
                remove_arc(a.to, v);
                deleted_nb[a.to]++;
                level[a.to] = std::max(level[a.to], level[v] + 1);
            }
            for (const Edge& e : sc) {
                if (add_or_improve(e.u, e.v, e.w)) ++shortcuts;
                add_or_improve(e.v, e.u, e.w);
            }
            std::vector<Arc> nb;
            nb.swap(adj[v]);
            for (const Arc& a : nb) {
                prio[a.to] = priority(a.to, nullptr, witness_limit_estimate);
                pq.push(prio[a.to], a.to);
            }
        }
        up = Graph::from_arcs(n, std::move(up_edges));
        adj.clear();
        adj.shrink_to_fit();
        preprocessing_seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        finished = true;
        return true;
    }
    uint32_t contracted_before_abort = 0;
    uint32_t initial_priorities_done = 0;
    bool has_deadline = false, timed_out = false;
    std::chrono::steady_clock::time_point deadline;
    size_t bytes() const { return up.arcs.size() * sizeof(Arc) + up.first.size() * sizeof(uint32_t); }

    Dist query(NodeId s, NodeId t, Search& F, Search& B, Stats& st, bool stall = true) const {
        F.reset();
        B.reset();
        if (s == t) return 0;
        F.label(s, 0);
        F.heap.update(s, 0);
        B.label(t, 0);
        B.heap.update(t, 0);
        Dist mu = INF;
        bool fwd = true;
        while (!F.heap.empty() || !B.heap.empty()) {
            // a direction is finished when its queue minimum cannot improve mu
            if (!F.heap.empty() && F.heap.min_key() >= mu) F.heap.clear();
            if (!B.heap.empty() && B.heap.min_key() >= mu) B.heap.clear();
            if (F.heap.empty() && B.heap.empty()) break;
            fwd = !fwd;
            if ((fwd ? F : B).heap.empty()) fwd = !fwd;
            Search& X = fwd ? F : B;
            Search& Y = fwd ? B : F;
            HeapItem top = X.heap.pop();
            NodeId v = top.id;
            ++st.settled;
            if (Y.dist[v] != INF && top.key + Y.dist[v] < mu) mu = top.key + Y.dist[v];
            const uint32_t b = up.first[v], e = up.first[v + 1];
            if (stall) {
                bool stalled = false;
                for (uint32_t i = b; i < e; ++i) {
                    const Arc& a = up.arcs[i];
                    if (X.dist[a.to] != INF && X.dist[a.to] + a.w < top.key) {
                        stalled = true;
                        break;
                    }
                }
                if (stalled) continue;
            }
            for (uint32_t i = b; i < e; ++i) {
                const Arc& a = up.arcs[i];
                Dist nd = top.key + a.w;
                ++st.relaxed;
                if (nd < X.dist[a.to]) {
                    X.label(a.to, nd);
                    X.heap.update(a.to, nd);
                }
            }
        }
        return mu;
    }

   private:
    struct LazyBinaryHeapSigned {
        using Item = std::pair<int64_t, NodeId>;
        std::priority_queue<Item, std::vector<Item>, std::greater<Item>> q;
        bool empty() const { return q.empty(); }
        int64_t top_key() const { return q.top().first; }
        void push(int64_t k, NodeId v) { q.push({k, v}); }
        Item pop() {
            Item t = q.top();
            q.pop();
            return t;
        }
    };

    std::vector<std::vector<Arc>> adj;  // remaining (uncontracted) graph
    std::vector<char> contracted;
    std::vector<uint32_t> deleted_nb, level;
    std::vector<Dist> wdist;
    std::vector<NodeId> wtouched;
    std::unique_ptr<DaryHeap<4>> wheap;

    void remove_arc(NodeId from, NodeId to) {
        auto& a = adj[from];
        for (size_t i = 0; i < a.size(); ++i)
            if (a[i].to == to) {
                a[i] = a.back();
                a.pop_back();
                return;
            }
    }
    bool add_or_improve(NodeId from, NodeId to, Weight w) {  // returns true if a new arc was created
        for (Arc& a : adj[from])
            if (a.to == to) {
                if (w < a.w) a.w = w;
                return false;
            }
        adj[from].push_back({to, w});
        return true;
    }

    // Simulates the contraction of v. Returns its priority; if out != nullptr the necessary shortcuts are stored.
    int64_t priority(NodeId v, std::vector<Edge>* out, uint32_t witness_limit) {
        const auto& nb = adj[v];
        int64_t added = 0;
        for (size_t i = 0; i < nb.size(); ++i) {
            NodeId u = nb[i].to;
            Dist limit = 0;
            for (size_t j = i + 1; j < nb.size(); ++j) limit = std::max<Dist>(limit, Dist(nb[i].w) + nb[j].w);
            if (i + 1 == nb.size()) break;
            if (has_deadline && (i & 15) == 0 && std::chrono::steady_clock::now() > deadline) {
                timed_out = true;
                break;
            }
            witness_search(u, v, limit, witness_limit);
            for (size_t j = i + 1; j < nb.size(); ++j) {
                Dist via = Dist(nb[i].w) + nb[j].w;
                if (wdist[nb[j].to] > via) {
                    ++added;
                    if (out) {
                        if (via > 0xFFFFFFFFull) throw std::runtime_error("CH: shortcut weight exceeds 32 bits");
                        out->push_back({u, nb[j].to, Weight(via)});
                    }
                }
            }
            for (NodeId x : wtouched) wdist[x] = INF;
            wtouched.clear();
            wheap->clear();
        }
        return 4 * (added - int64_t(nb.size())) + 2 * int64_t(deleted_nb[v]) + int64_t(level[v]);
    }

    void witness_search(NodeId src, NodeId skip, Dist limit, uint32_t witness_limit) {
        wdist[src] = 0;
        wtouched.push_back(src);
        wheap->update(src, 0);
        uint32_t settled = 0;
        while (!wheap->empty()) {
            HeapItem top = wheap->pop();
            if (top.key > limit || ++settled > witness_limit) break;
            for (const Arc& a : adj[top.id]) {
                if (a.to == skip) continue;
                Dist nd = top.key + a.w;
                if (nd < wdist[a.to]) {
                    if (wdist[a.to] == INF) wtouched.push_back(a.to);
                    wdist[a.to] = nd;
                    wheap->update(a.to, nd);
                }
            }
        }
    }
};

}  // namespace sp
