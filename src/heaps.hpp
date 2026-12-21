// heaps.hpp - priority queues compared in the thesis.
// Common interface:  update(id, key)  insert, or decrease the key of an element already in the queue
//                    pop()            remove and return the minimum {key, id}
//                    empty(), clear()
// "Lazy" queues do not support decrease-key: update() inserts a duplicate and the caller discards stale
// entries (key > dist[id]) after pop().
#pragma once
#include <queue>

#include "graph.hpp"

namespace sp {

struct HeapItem {
    Dist key;
    NodeId id;
};

// Addressable implicit d-ary heap (d = 2 is the classical binary heap).
template <int D>
class DaryHeap {
    std::vector<HeapItem> h;
    std::vector<uint32_t> pos;

    void up(size_t i) {
        HeapItem it = h[i];
        while (i > 0) {
            size_t p = (i - 1) / D;
            if (h[p].key <= it.key) break;
            h[i] = h[p];
            pos[h[i].id] = uint32_t(i);
            i = p;
        }
        h[i] = it;
        pos[it.id] = uint32_t(i);
    }
    void down(size_t i) {
        HeapItem it = h[i];
        const size_t n = h.size();
        for (;;) {
            size_t c = i * D + 1;
            if (c >= n) break;
            size_t e = std::min(c + D, n), b = c;
            for (size_t j = c + 1; j < e; ++j)
                if (h[j].key < h[b].key) b = j;
            if (h[b].key >= it.key) break;
            h[i] = h[b];
            pos[h[i].id] = uint32_t(i);
            i = b;
        }
        h[i] = it;
        pos[it.id] = uint32_t(i);
    }

   public:
    explicit DaryHeap(NodeId n) : pos(n, NONE) {}
    bool empty() const { return h.empty(); }
    size_t size() const { return h.size(); }
    bool contains(NodeId id) const { return pos[id] != NONE; }
    Dist min_key() const { return h[0].key; }
    void clear() {
        for (const HeapItem& it : h) pos[it.id] = NONE;
        h.clear();
    }
    void update(NodeId id, Dist key) {
        if (pos[id] == NONE) {
            h.push_back({key, id});
            up(h.size() - 1);
        } else {
            h[pos[id]].key = key;
            up(pos[id]);
        }
    }
    HeapItem pop() {
        HeapItem top = h[0];
        pos[top.id] = NONE;
        HeapItem last = h.back();
        h.pop_back();
        if (!h.empty()) {
            h[0] = last;
            down(0);
        }
        return top;
    }
};

// Pairing heap (Fredman, Sedgewick, Sleator, Tarjan 1986), two-pass variant, array based.
class PairingHeap {
    std::vector<Dist> key;
    std::vector<NodeId> child, next, prev;  // prev = parent for a first child, left sibling otherwise
    std::vector<char> in;
    std::vector<NodeId> tmp;
    NodeId root = NONE;
    size_t count = 0;

    NodeId meld(NodeId a, NodeId b) {
        if (key[b] < key[a]) std::swap(a, b);
        next[b] = child[a];
        if (child[a] != NONE) prev[child[a]] = b;
        prev[b] = a;
        child[a] = b;
        return a;
    }

   public:
    explicit PairingHeap(NodeId n) : key(n), child(n, NONE), next(n, NONE), prev(n, NONE), in(n, 0) {}
    bool empty() const { return root == NONE; }
    size_t size() const { return count; }
    void clear() {
        while (!empty()) pop();
    }
    void update(NodeId v, Dist k) {
        if (!in[v]) {
            in[v] = 1;
            ++count;
            key[v] = k;
            child[v] = next[v] = prev[v] = NONE;
            root = (root == NONE) ? v : meld(root, v);
            return;
        }
        key[v] = k;
        if (v == root) return;
        NodeId p = prev[v];
        if (child[p] == v)
            child[p] = next[v];
        else
            next[p] = next[v];
        if (next[v] != NONE) prev[next[v]] = p;
        next[v] = prev[v] = NONE;
        root = meld(root, v);
    }
    HeapItem pop() {
        NodeId r = root;
        HeapItem top{key[r], r};
        in[r] = 0;
        --count;
        tmp.clear();
        for (NodeId c = child[r]; c != NONE;) {  // first pass: meld pairs left to right
            NodeId a = c, b = next[c];
            if (b == NONE) {
                next[a] = prev[a] = NONE;
                tmp.push_back(a);
                break;
            }
            c = next[b];
            next[a] = prev[a] = next[b] = prev[b] = NONE;
            tmp.push_back(meld(a, b));
        }
        child[r] = NONE;
        if (tmp.empty()) {
            root = NONE;
        } else {  // second pass: meld right to left
            NodeId acc = tmp.back();
            for (size_t i = tmp.size() - 1; i-- > 0;) acc = meld(tmp[i], acc);
            prev[acc] = next[acc] = NONE;
            root = acc;
        }
        return top;
    }
};

// Binary heap without decrease-key (std::priority_queue with lazy deletion) - the variant most often
// found in textbooks and competitive-programming code.
class LazyBinaryHeap {
    struct Cmp {
        bool operator()(const HeapItem& a, const HeapItem& b) const { return a.key > b.key; }
    };
    std::priority_queue<HeapItem, std::vector<HeapItem>, Cmp> q;

   public:
    explicit LazyBinaryHeap(NodeId) {}
    bool empty() const { return q.empty(); }
    size_t size() const { return q.size(); }
    void clear() {
        while (!q.empty()) q.pop();
    }
    void update(NodeId id, Dist key) { q.push({key, id}); }
    HeapItem pop() {
        HeapItem t = q.top();
        q.pop();
        return t;
    }
};

// Monotone radix heap (Ahuja, Mehlhorn, Orlin, Tarjan 1990), one-level, lazy deletion.
// Requires that keys never fall below the last extracted minimum, which Dijkstra's algorithm guarantees.
class RadixHeap {
    std::vector<HeapItem> b[65];
    Dist last = 0;
    size_t count = 0;
    static int bucket_of(Dist key, Dist last) { return key == last ? 0 : 64 - __builtin_clzll(key ^ last); }

   public:
    explicit RadixHeap(NodeId) {}
    bool empty() const { return count == 0; }
    size_t size() const { return count; }
    void clear() {
        for (auto& v : b) v.clear();
        last = 0;
        count = 0;
    }
    void update(NodeId id, Dist key) {
        b[bucket_of(key, last)].push_back({key, id});
        ++count;
    }
    HeapItem pop() {
        if (b[0].empty()) {
            int i = 1;
            while (b[i].empty()) ++i;
            Dist mn = b[i][0].key;
            for (const HeapItem& it : b[i]) mn = std::min(mn, it.key);
            last = mn;
            for (const HeapItem& it : b[i]) b[bucket_of(it.key, last)].push_back(it);
            b[i].clear();
        }
        HeapItem t = b[0].back();
        b[0].pop_back();
        --count;
        return t;
    }
};

}  // namespace sp
