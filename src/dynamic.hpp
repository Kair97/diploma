// dynamic.hpp - dynamic shortest path tree (SPT) for link-state routing.
// A router keeps the SPT rooted at itself. When a link changes its cost, fails or recovers, the tree is
// repaired locally instead of being recomputed from scratch (incremental SPF, in the spirit of
// Ramalingam & Reps and Narvaez, Siu & Tzeng). Undirected networks: a link is a pair of opposite arcs.
#pragma once
#include "heaps.hpp"

namespace sp {

class DynamicSPT {
   public:
    static constexpr Weight DOWN = 0xFFFFFFFFu;  // weight of a failed link

    Graph g;                     // private copy with mutable weights
    std::vector<uint32_t> twin;  // twin[a] = index of the opposite arc
    std::vector<Dist> dist;
    std::vector<NodeId> parent;
    NodeId source;
    uint64_t last_affected = 0;  // vertices whose label was recomputed by the last update

    DynamicSPT(const Graph& graph, NodeId s) : g(graph), source(s), heap(graph.n), mark(graph.n, 0) {
        twin.resize(g.m());
        for (NodeId v = 0; v < g.n; ++v)
            for (uint32_t i = g.first[v]; i < g.first[v + 1]; ++i) {
                NodeId u = g.arcs[i].to;
                auto b = g.arcs.begin() + g.first[u], e = g.arcs.begin() + g.first[u + 1];
                auto it = std::lower_bound(b, e, v, [](const Arc& a, NodeId key) { return a.to < key; });
                if (it == e || it->to != v) throw std::runtime_error("DynamicSPT needs a symmetric graph");
                twin[i] = uint32_t(it - g.arcs.begin());
            }
        recompute();
    }

    // Static baseline: full Dijkstra on the current weights.
    void recompute() {
        dist.assign(g.n, INF);
        parent.assign(g.n, NONE);
        dist[source] = 0;
        heap.update(source, 0);
        last_affected = 0;
        propagate();
    }

    NodeId tail_of(uint32_t arc) const { return g.arcs[twin[arc]].to; }

    // Set the cost of the link containing arc `a` (both directions) and repair the tree.
    void set_link_weight(uint32_t a, Weight nw) {
        Weight old = g.arcs[a].w;
        NodeId u = tail_of(a), v = g.arcs[a].to;
        g.arcs[a].w = nw;
        g.arcs[twin[a]].w = nw;
        last_affected = 0;
        if (nw == old) return;
        if (nw < old) {  // cost decrease / link recovery: the link may offer a shorter route in either direction
            try_relax(u, v, nw);
            try_relax(v, u, nw);
            propagate();
            return;
        }
        // cost increase / link failure: only matters if the link is a tree edge
        NodeId root;
        if (parent[v] == u)
            root = v;
        else if (parent[u] == v)
            root = u;
        else
            return;
        // 1. the subtree hanging below the link loses its labels
        sub.clear();
        sub.push_back(root);
        mark[root] = 1;
        for (size_t k = 0; k < sub.size(); ++k) {
            NodeId x = sub[k];
            for (uint32_t i = g.first[x]; i < g.first[x + 1]; ++i) {
                NodeId y = g.arcs[i].to;
                if (!mark[y] && parent[y] == x) {
                    mark[y] = 1;
                    sub.push_back(y);
                }
            }
        }
        for (NodeId x : sub) dist[x] = INF, parent[x] = NONE;
        // 2. every affected vertex is re-attached through its best neighbour outside the subtree
        for (NodeId x : sub) {
            for (uint32_t i = g.first[x]; i < g.first[x + 1]; ++i) {
                const Arc& arc = g.arcs[i];
                if (arc.w == DOWN || mark[arc.to] || dist[arc.to] == INF) continue;
                if (dist[arc.to] + arc.w < dist[x]) dist[x] = dist[arc.to] + arc.w, parent[x] = arc.to;
            }
            if (dist[x] != INF) heap.update(x, dist[x]);
        }
        for (NodeId x : sub) mark[x] = 0;
        // 3. Dijkstra restricted to the affected region
        propagate();
        last_affected = std::max<uint64_t>(last_affected, sub.size());
    }

   private:
    DaryHeap<4> heap;
    std::vector<char> mark;
    std::vector<NodeId> sub;

    void try_relax(NodeId from, NodeId to, Weight w) {
        if (w == DOWN || dist[from] == INF) return;
        if (dist[from] + w < dist[to]) {
            dist[to] = dist[from] + w;
            parent[to] = from;
            heap.update(to, dist[to]);
        }
    }
    void propagate() {
        while (!heap.empty()) {
            HeapItem top = heap.pop();
            NodeId v = top.id;
            ++last_affected;
            for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
                const Arc& a = g.arcs[i];
                if (a.w == DOWN) continue;
                Dist nd = top.key + a.w;
                if (nd < dist[a.to]) {
                    dist[a.to] = nd;
                    parent[a.to] = v;
                    heap.update(a.to, nd);
                }
            }
        }
    }
};

}  // namespace sp
