// sssp.hpp - single-source shortest path algorithms (non-negative integer weights).
#pragma once
#include <deque>

#include "heaps.hpp"

namespace sp {

// Dijkstra's algorithm, generic in the priority queue.
template <class Heap>
void dijkstra(const Graph& g, NodeId s, std::vector<Dist>& dist, Stats& st) {
    dist.assign(g.n, INF);
    Heap heap(g.n);
    dist[s] = 0;
    heap.update(s, 0);
    while (!heap.empty()) {
        HeapItem top = heap.pop();
        NodeId v = top.id;
        if (top.key > dist[v]) continue;  // stale entry of a lazy queue
        ++st.settled;
        for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
            const Arc& a = g.arcs[i];
            Dist nd = top.key + a.w;
            ++st.relaxed;
            if (nd < dist[a.to]) {
                dist[a.to] = nd;
                heap.update(a.to, nd);
            }
        }
    }
}

// Dial's implementation of Dijkstra's algorithm: a circular array of C+1 buckets, C = maximum arc weight.
// Running time O(m + D) where D is the largest finite distance.
inline void dial(const Graph& g, NodeId s, std::vector<Dist>& dist, Stats& st) {
    Weight C = 1;
    for (const Arc& a : g.arcs) C = std::max(C, a.w);
    const size_t nb = size_t(C) + 1;
    std::vector<std::vector<NodeId>> bucket(nb);
    dist.assign(g.n, INF);
    dist[s] = 0;
    bucket[0].push_back(s);
    size_t pending = 1;
    for (Dist d = 0; pending > 0; ++d) {
        std::vector<NodeId>& b = bucket[d % nb];
        for (size_t k = 0; k < b.size(); ++k) {  // index loop: zero-weight arcs may append to b
            NodeId v = b[k];
            --pending;
            if (dist[v] != d) continue;  // stale entry
            ++st.settled;
            for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
                const Arc& a = g.arcs[i];
                Dist nd = d + a.w;
                ++st.relaxed;
                if (nd < dist[a.to]) {
                    dist[a.to] = nd;
                    bucket[nd % nb].push_back(a.to);
                    ++pending;
                }
            }
        }
        b.clear();
    }
}

// Bellman-Ford with in-place updates and early termination. st.rounds = number of passes over the arcs.
inline void bellman_ford(const Graph& g, NodeId s, std::vector<Dist>& dist, Stats& st) {
    dist.assign(g.n, INF);
    dist[s] = 0;
    bool changed = true;
    while (changed) {
        changed = false;
        ++st.rounds;
        for (NodeId v = 0; v < g.n; ++v) {
            Dist dv = dist[v];
            if (dv == INF) continue;
            for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
                const Arc& a = g.arcs[i];
                ++st.relaxed;
                if (dv + a.w < dist[a.to]) {
                    dist[a.to] = dv + a.w;
                    changed = true;
                }
            }
        }
    }
}

// Queue-based label-correcting algorithm (Bellman-Ford-Moore, also known as SPFA).
// With slf = true the "small label first" rule of Bertsekas is applied.
inline void spfa(const Graph& g, NodeId s, std::vector<Dist>& dist, Stats& st, bool slf = false) {
    dist.assign(g.n, INF);
    std::vector<char> inq(g.n, 0);
    std::deque<NodeId> q;
    dist[s] = 0;
    q.push_back(s);
    inq[s] = 1;
    while (!q.empty()) {
        NodeId v = q.front();
        q.pop_front();
        inq[v] = 0;
        ++st.settled;  // here: number of scans (a vertex may be scanned many times)
        Dist dv = dist[v];
        for (uint32_t i = g.first[v], e = g.first[v + 1]; i < e; ++i) {
            const Arc& a = g.arcs[i];
            ++st.relaxed;
            if (dv + a.w < dist[a.to]) {
                dist[a.to] = dv + a.w;
                if (!inq[a.to]) {
                    inq[a.to] = 1;
                    if (slf && !q.empty() && dist[a.to] < dist[q.front()])
                        q.push_front(a.to);
                    else
                        q.push_back(a.to);
                }
            }
        }
    }
}

}  // namespace sp
