// graph.hpp - static graph in compressed sparse row (CSR) form, loaders and generators.
// Part of the experimental framework for the thesis
// "Development and analysis of algorithms for finding shortest paths in network systems".
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <limits>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace sp {

using NodeId = uint32_t;
using Weight = uint32_t;
using Dist = uint64_t;

constexpr Dist INF = std::numeric_limits<Dist>::max() / 4;
constexpr NodeId NONE = 0xFFFFFFFFu;

struct Arc {
    NodeId to;
    Weight w;
};
struct Edge {
    NodeId u, v;
    Weight w;
};

// Operation counters shared by all algorithms (machine-independent cost measures).
struct Stats {
    uint64_t settled = 0;  // vertices removed from the queue with a final label
    uint64_t relaxed = 0;  // arcs scanned
    uint64_t rounds = 0;   // passes (Bellman-Ford) / other algorithm-specific counter
    void clear() { settled = relaxed = rounds = 0; }
};

struct Graph {
    NodeId n = 0;
    std::vector<uint32_t> first;  // size n+1
    std::vector<Arc> arcs;        // size m, arcs of v are arcs[first[v] .. first[v+1])
    std::vector<double> x, y;     // optional coordinates (empty if unknown)
    std::string name;

    size_t m() const { return arcs.size(); }
    uint32_t deg(NodeId v) const { return first[v + 1] - first[v]; }
    bool has_coords() const { return x.size() == n && n > 0; }

    // Build from a list of directed arcs. Self-loops are dropped; of parallel arcs the cheapest is kept.
    static Graph from_arcs(NodeId n, std::vector<Edge> e) {
        e.erase(std::remove_if(e.begin(), e.end(), [](const Edge& a) { return a.u == a.v; }), e.end());
        std::sort(e.begin(), e.end(), [](const Edge& a, const Edge& b) {
            if (a.u != b.u) return a.u < b.u;
            if (a.v != b.v) return a.v < b.v;
            return a.w < b.w;
        });
        e.erase(std::unique(e.begin(), e.end(), [](const Edge& a, const Edge& b) { return a.u == b.u && a.v == b.v; }),
                e.end());
        Graph g;
        g.n = n;
        g.first.assign(n + 1, 0);
        for (const Edge& a : e) g.first[a.u + 1]++;
        for (NodeId v = 0; v < n; ++v) g.first[v + 1] += g.first[v];
        g.arcs.resize(e.size());
        for (size_t i = 0; i < e.size(); ++i) g.arcs[i] = {e[i].v, e[i].w};  // already sorted by tail
        return g;
    }

    // Build an undirected (symmetric) graph: every edge becomes two opposite arcs of equal weight.
    static Graph from_undirected(NodeId n, const std::vector<Edge>& e) {
        std::vector<Edge> a;
        a.reserve(e.size() * 2);
        for (const Edge& x : e) {
            a.push_back(x);
            a.push_back({x.v, x.u, x.w});
        }
        return from_arcs(n, std::move(a));
    }

    Graph reversed() const {
        std::vector<Edge> e;
        e.reserve(m());
        for (NodeId v = 0; v < n; ++v)
            for (uint32_t i = first[v]; i < first[v + 1]; ++i) e.push_back({arcs[i].to, v, arcs[i].w});
        Graph r = from_arcs(n, std::move(e));
        r.x = x;
        r.y = y;
        r.name = name + "^R";
        return r;
    }

    bool is_symmetric() const {
        for (NodeId v = 0; v < n; ++v)
            for (uint32_t i = first[v]; i < first[v + 1]; ++i) {
                NodeId u = arcs[i].to;
                auto b = arcs.begin() + first[u], e = arcs.begin() + first[u + 1];
                auto it = std::lower_bound(b, e, v, [](const Arc& a, NodeId key) { return a.to < key; });
                if (it == e || it->to != v || it->w != arcs[i].w) return false;
            }
        return true;
    }
};

// Restrict a symmetric graph to its largest connected component (vertices are renumbered, order preserved).
inline Graph largest_component(const Graph& g) {
    std::vector<NodeId> comp(g.n, NONE), stack;
    NodeId best = NONE, ncomp = 0;
    size_t best_size = 0;
    for (NodeId s = 0; s < g.n; ++s) {
        if (comp[s] != NONE) continue;
        size_t size = 0;
        comp[s] = ncomp;
        stack.push_back(s);
        while (!stack.empty()) {
            NodeId v = stack.back();
            stack.pop_back();
            ++size;
            for (uint32_t i = g.first[v]; i < g.first[v + 1]; ++i)
                if (comp[g.arcs[i].to] == NONE) {
                    comp[g.arcs[i].to] = ncomp;
                    stack.push_back(g.arcs[i].to);
                }
        }
        if (size > best_size) best_size = size, best = ncomp;
        ++ncomp;
    }
    if (best_size == g.n) return g;
    std::vector<NodeId> id(g.n, NONE);
    NodeId k = 0;
    for (NodeId v = 0; v < g.n; ++v)
        if (comp[v] == best) id[v] = k++;
    std::vector<Edge> e;
    for (NodeId v = 0; v < g.n; ++v)
        if (id[v] != NONE)
            for (uint32_t i = g.first[v]; i < g.first[v + 1]; ++i) e.push_back({id[v], id[g.arcs[i].to], g.arcs[i].w});
    Graph r = Graph::from_arcs(k, std::move(e));
    if (g.has_coords()) {
        r.x.resize(k);
        r.y.resize(k);
        for (NodeId v = 0; v < g.n; ++v)
            if (id[v] != NONE) r.x[id[v]] = g.x[v], r.y[id[v]] = g.y[v];
    }
    r.name = g.name;
    return r;
}

// ---------------------------------------------------------------- loaders

// 9th DIMACS Implementation Challenge format: "p sp n m", "a u v w" (1-based ids).
inline Graph read_dimacs(const std::string& gr_path, const std::string& co_path = "") {
    FILE* f = std::fopen(gr_path.c_str(), "rb");
    if (!f) throw std::runtime_error("cannot open " + gr_path);
    std::vector<Edge> e;
    NodeId n = 0;
    char line[256];
    while (std::fgets(line, sizeof line, f)) {
        if (line[0] == 'a') {
            unsigned long u, v, w;
            if (std::sscanf(line + 1, "%lu %lu %lu", &u, &v, &w) == 3)
                e.push_back({NodeId(u - 1), NodeId(v - 1), Weight(w)});
        } else if (line[0] == 'p') {
            unsigned long nn, mm;
            char tag[16];
            if (std::sscanf(line + 1, "%15s %lu %lu", tag, &nn, &mm) == 3) {
                n = NodeId(nn);
                e.reserve(mm);
            }
        }
    }
    std::fclose(f);
    Graph g = Graph::from_arcs(n, std::move(e));
    if (!co_path.empty()) {
        FILE* c = std::fopen(co_path.c_str(), "rb");
        if (!c) throw std::runtime_error("cannot open " + co_path);
        g.x.assign(n, 0);
        g.y.assign(n, 0);
        while (std::fgets(line, sizeof line, c))
            if (line[0] == 'v') {
                unsigned long id;
                long cx, cy;
                if (std::sscanf(line + 1, "%lu %ld %ld", &id, &cx, &cy) == 3 && id >= 1 && id <= n)
                    g.x[id - 1] = double(cx), g.y[id - 1] = double(cy);
            }
        std::fclose(c);
    }
    return g;
}

// Plain edge list "u v" per line ('#' or '%' comments), as distributed by SNAP. The list is treated as
// undirected; integer weights are drawn uniformly from [1, maxw] with a fixed seed (the data are unweighted).
inline Graph read_edge_list(const std::string& path, Weight maxw, uint64_t seed) {
    FILE* f = std::fopen(path.c_str(), "rb");
    if (!f) throw std::runtime_error("cannot open " + path);
    std::unordered_map<unsigned long long, NodeId> id;
    std::vector<Edge> e;
    std::mt19937_64 rng(seed);
    char line[256];
    auto get = [&](unsigned long long raw) {
        auto it = id.find(raw);
        if (it != id.end()) return it->second;
        NodeId k = NodeId(id.size());
        id.emplace(raw, k);
        return k;
    };
    while (std::fgets(line, sizeof line, f)) {
        if (line[0] == '#' || line[0] == '%') continue;
        unsigned long long a, b;
        if (std::sscanf(line, "%llu %llu", &a, &b) != 2) continue;
        NodeId u = get(a), v = get(b);
        if (u == v) continue;
        if (u > v) std::swap(u, v);
        e.push_back({u, v, 1});
    }
    std::fclose(f);
    // deduplicate undirected pairs before assigning weights so that both arcs get the same weight
    std::sort(e.begin(), e.end(), [](const Edge& a, const Edge& b) { return a.u != b.u ? a.u < b.u : a.v < b.v; });
    e.erase(std::unique(e.begin(), e.end(), [](const Edge& a, const Edge& b) { return a.u == b.u && a.v == b.v; }),
            e.end());
    for (Edge& x : e) x.w = Weight(1 + rng() % maxw);
    return Graph::from_undirected(NodeId(id.size()), e);
}

// ---------------------------------------------------------------- generators (all undirected)

// W x H grid, 4-neighbourhood, uniform random integer weights in [1, maxw].
inline Graph gen_grid(NodeId W, NodeId H, Weight maxw, uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::vector<Edge> e;
    e.reserve(size_t(2) * W * H);
    for (NodeId r = 0; r < H; ++r)
        for (NodeId c = 0; c < W; ++c) {
            NodeId v = r * W + c;
            if (c + 1 < W) e.push_back({v, v + 1, Weight(1 + rng() % maxw)});
            if (r + 1 < H) e.push_back({v, v + W, Weight(1 + rng() % maxw)});
        }
    Graph g = Graph::from_undirected(W * H, e);
    g.x.resize(g.n);
    g.y.resize(g.n);
    for (NodeId v = 0; v < g.n; ++v) g.x[v] = v % W, g.y[v] = v / W;
    return g;
}

// Erdos-Renyi G(n, m): m distinct random pairs, uniform weights in [1, maxw].
inline Graph gen_gnm(NodeId n, uint64_t m, Weight maxw, uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::vector<Edge> e;
    e.reserve(m + m / 16);
    // oversample slightly, duplicates are removed by from_arcs
    for (uint64_t i = 0; i < m; ++i) {
        NodeId u = NodeId(rng() % n), v = NodeId(rng() % n);
        if (u == v) {
            --i;
            continue;
        }
        if (u > v) std::swap(u, v);
        e.push_back({u, v, Weight(1 + rng() % maxw)});
    }
    std::sort(e.begin(), e.end(), [](const Edge& a, const Edge& b) { return a.u != b.u ? a.u < b.u : a.v < b.v; });
    e.erase(std::unique(e.begin(), e.end(), [](const Edge& a, const Edge& b) { return a.u == b.u && a.v == b.v; }),
            e.end());
    return Graph::from_undirected(n, e);
}

// Barabasi-Albert preferential attachment: every new vertex attaches to k existing vertices chosen with
// probability proportional to their degree (scale-free degree distribution, as in AS-level Internet graphs).
inline Graph gen_ba(NodeId n, uint32_t k, Weight maxw, uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::vector<NodeId> ends;  // every vertex appears once per incident edge
    std::vector<Edge> e;
    ends.reserve(size_t(2) * n * k);
    e.reserve(size_t(n) * k);
    NodeId n0 = k + 1;
    for (NodeId u = 0; u < n0; ++u)
        for (NodeId v = u + 1; v < n0; ++v) {
            e.push_back({u, v, Weight(1 + rng() % maxw)});
            ends.push_back(u);
            ends.push_back(v);
        }
    std::vector<NodeId> chosen;
    for (NodeId v = n0; v < n; ++v) {
        chosen.clear();
        while (chosen.size() < k) {
            NodeId u = ends[rng() % ends.size()];
            if (std::find(chosen.begin(), chosen.end(), u) == chosen.end()) chosen.push_back(u);
        }
        for (NodeId u : chosen) {
            e.push_back({u, v, Weight(1 + rng() % maxw)});
            ends.push_back(u);
            ends.push_back(v);
        }
    }
    return Graph::from_undirected(n, e);
}

// Random geometric graph: n points uniform in a square, two points are linked if their Euclidean distance is
// at most r, where r is chosen so that the expected degree equals avg_deg. The link weight is the rounded-up
// distance (delay proportional to length). A standard model of wireless ad hoc / sensor networks and a simple
// stand-in for a geographically embedded backbone.
inline Graph gen_rgg(NodeId n, double avg_deg, uint64_t seed) {
    const double side = 1e6;
    std::mt19937_64 rng(seed);
    std::uniform_real_distribution<double> U(0.0, side);
    std::vector<double> x(n), y(n);
    for (NodeId v = 0; v < n; ++v) x[v] = U(rng), y[v] = U(rng);
    const double pi = 3.14159265358979323846;
    double r = side * std::sqrt(avg_deg / (pi * n));
    uint32_t cells = std::max<uint32_t>(1, uint32_t(side / r));
    double cs = side / cells;
    std::vector<std::vector<NodeId>> bucket(size_t(cells) * cells);
    auto cell = [&](double c) { return std::min<uint32_t>(cells - 1, uint32_t(c / cs)); };
    for (NodeId v = 0; v < n; ++v) bucket[size_t(cell(y[v])) * cells + cell(x[v])].push_back(v);
    std::vector<Edge> e;
    for (NodeId v = 0; v < n; ++v) {
        uint32_t cx = cell(x[v]), cy = cell(y[v]);
        for (int dy = -1; dy <= 1; ++dy)
            for (int dx = -1; dx <= 1; ++dx) {
                int bx = int(cx) + dx, by = int(cy) + dy;
                if (bx < 0 || by < 0 || bx >= int(cells) || by >= int(cells)) continue;
                for (NodeId u : bucket[size_t(by) * cells + bx]) {
                    if (u <= v) continue;
                    double d = std::hypot(x[u] - x[v], y[u] - y[v]);
                    if (d <= r) e.push_back({v, u, Weight(std::max(1.0, std::ceil(d)))});
                }
            }
    }
    Graph g = Graph::from_undirected(n, e);
    g.x = std::move(x);
    g.y = std::move(y);
    return g;
}

inline std::vector<std::string> split(const std::string& s, char sep) {
    std::vector<std::string> out;
    std::stringstream ss(s);
    std::string item;
    while (std::getline(ss, item, sep)) out.push_back(item);
    return out;
}

// Graph specification strings used by the command-line tools:
//   dimacs,<file.gr>[,<file.co>]      grid,<W>,<H>,<maxw>,<seed>     gnm,<n>,<m>,<maxw>,<seed>
//   ba,<n>,<k>,<maxw>,<seed>          rgg,<n>,<avgdeg>,<seed>        snap,<file>,<maxw>,<seed>
// Every graph is reduced to its largest connected component.
inline Graph make_graph(const std::string& spec) {
    auto p = split(spec, ',');
    auto num = [&](size_t i) { return std::strtoull(p.at(i).c_str(), nullptr, 10); };
    Graph g;
    if (p[0] == "dimacs")
        g = read_dimacs(p.at(1), p.size() > 2 ? p[2] : "");
    else if (p[0] == "grid")
        g = gen_grid(NodeId(num(1)), NodeId(num(2)), Weight(num(3)), num(4));
    else if (p[0] == "gnm")
        g = gen_gnm(NodeId(num(1)), num(2), Weight(num(3)), num(4));
    else if (p[0] == "ba")
        g = gen_ba(NodeId(num(1)), uint32_t(num(2)), Weight(num(3)), num(4));
    else if (p[0] == "rgg")
        g = gen_rgg(NodeId(num(1)), std::strtod(p.at(2).c_str(), nullptr), num(3));
    else if (p[0] == "snap")
        g = read_edge_list(p.at(1), Weight(num(2)), num(3));
    else
        throw std::runtime_error("unknown graph spec: " + spec);
    std::string label = spec;  // commas would break the CSV output
    std::replace(label.begin(), label.end(), ',', ':');
    g.name = label;
    if (g.is_symmetric()) {
        Graph c = largest_component(g);
        c.name = label;
        return c;
    }
    return g;
}

}  // namespace sp
