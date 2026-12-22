/* Shortest-path engine of the site.
 * A JavaScript port of the C++ framework of the thesis (src/sssp.hpp, p2p.hpp, dynamic.hpp).
 * Every algorithm runs to completion and returns a trace (the order in which vertices were settled),
 * which the page then replays as an animation. Works in the browser and in Node (tools/build_data.js). */
(function (root) {
  'use strict';

  var INF = 0xFFFFFFFF;

  // ---------------------------------------------------------------- graph
  // Undirected network: edge e joins eu[e] and ev[e] with weight ew[e]; stored as CSR with two arcs per edge.
  function makeGraph(n, eu, ev, ew, x, y) {
    var m = eu.length, first = new Uint32Array(n + 1), i, v;
    for (i = 0; i < m; i++) { first[eu[i] + 1]++; first[ev[i] + 1]++; }
    for (v = 0; v < n; v++) first[v + 1] += first[v];
    var to = new Uint32Array(2 * m), w = new Uint32Array(2 * m), eid = new Uint32Array(2 * m);
    var fill = first.slice(0, n);
    for (i = 0; i < m; i++) {
      var a = fill[eu[i]]++, b = fill[ev[i]]++;
      to[a] = ev[i]; w[a] = ew[i]; eid[a] = i;
      to[b] = eu[i]; w[b] = ew[i]; eid[b] = i;
    }
    return { n: n, m: m, first: first, to: to, w: w, eid: eid, eu: eu, ev: ev, ew: ew, x: x, y: y };
  }

  // ---------------------------------------------------------------- addressable binary heap
  function Heap(n) {
    this.h = new Int32Array(n); this.pos = new Int32Array(n).fill(-1); this.key = new Float64Array(n); this.size = 0;
  }
  Heap.prototype.update = function (v, k) {
    var h = this.h, pos = this.pos, key = this.key, i = pos[v];
    if (i < 0) i = this.size++;
    key[v] = k;
    while (i > 0) {
      var p = (i - 1) >> 1, u = h[p];
      if (key[u] <= k) break;
      h[i] = u; pos[u] = i; i = p;
    }
    h[i] = v; pos[v] = i;
  };
  Heap.prototype.pop = function () {
    var h = this.h, pos = this.pos, key = this.key, top = h[0], last = h[--this.size];
    pos[top] = -1;
    if (this.size > 0) {
      var i = 0, n = this.size, k = key[last];
      for (;;) {
        var c = 2 * i + 1;
        if (c >= n) break;
        if (c + 1 < n && key[h[c + 1]] < key[h[c]]) c++;
        if (key[h[c]] >= k) break;
        h[i] = h[c]; pos[h[i]] = i; i = c;
      }
      h[i] = last; pos[last] = i;
    }
    return top;
  };
  Heap.prototype.clear = function () { for (var i = 0; i < this.size; i++) this.pos[this.h[i]] = -1; this.size = 0; };
  Heap.prototype.minKey = function () { return this.key[this.h[0]]; };

  function pathFromParents(parent, s, t) {
    var p = [];
    for (var v = t; v !== -1; v = parent[v]) { p.push(v); if (v === s) break; }
    return p.reverse();
  }

  // ---------------------------------------------------------------- Dijkstra / A* (one core)
  // t = -1 computes the whole shortest path tree. h (optional) is a consistent lower bound on dist(v, t).
  function search(g, s, t, h) {
    var n = g.n, first = g.first, to = g.to, w = g.w;
    var dist = new Uint32Array(n).fill(INF), parent = new Int32Array(n).fill(-1), done = new Uint8Array(n);
    var touch = new Int32Array(n).fill(-1), settleAt = new Int32Array(n).fill(-1);
    var order = [], qsize = [], heap = new Heap(n), relaxed = 0, peak = 0;
    dist[s] = 0; touch[s] = 0; heap.update(s, h ? h(s) : 0);
    while (heap.size > 0) {
      if (heap.size > peak) peak = heap.size;
      var v = heap.pop();
      done[v] = 1; settleAt[v] = order.length; order.push(v); qsize.push(heap.size);
      if (v === t) break;
      var dv = dist[v];
      for (var i = first[v], e = first[v + 1]; i < e; i++) {
        var u = to[i]; relaxed++;
        if (done[u]) continue;
        var nd = dv + w[i];
        if (nd < dist[u]) {
          if (touch[u] < 0) touch[u] = order.length;
          dist[u] = nd; parent[u] = v;
          heap.update(u, h ? nd + h(u) : nd);
        }
      }
    }
    return {
      dist: dist, parent: parent, order: Int32Array.from(order), qsize: Uint32Array.from(qsize), touch: touch, settleAt: settleAt,
      relaxed: relaxed, peak: peak, settled: order.length, d: t >= 0 ? dist[t] : 0,
      path: t >= 0 && dist[t] !== INF ? pathFromParents(parent, s, t) : []
    };
  }
  function dijkstra(g, s, t) { return search(g, s, t === undefined ? -1 : t, null); }

  // The same loop once more, written out step by step for the small explainer on the page:
  // ['settle', v] when v leaves the queue with its final label, and ['relax', v, u, old, candidate, w] for every
  // arc v-u that is examined (the label of u improves when candidate < old).
  function relaxTrace(g, s) {
    var n = g.n, first = g.first, to = g.to, w = g.w;
    var dist = new Uint32Array(n).fill(INF), parent = new Int32Array(n).fill(-1), done = new Uint8Array(n), heap = new Heap(n), events = [];
    dist[s] = 0; heap.update(s, 0);
    while (heap.size > 0) {
      var v = heap.pop(), dv = dist[v];
      done[v] = 1; events.push(['settle', v]);
      for (var i = first[v], e = first[v + 1]; i < e; i++) {
        var u = to[i];
        if (done[u]) continue;
        var nd = dv + w[i];
        events.push(['relax', v, u, dist[u], nd, w[i]]);
        if (nd < dist[u]) { dist[u] = nd; parent[u] = v; heap.update(u, nd); }
      }
    }
    return { events: events, dist: dist, parent: parent };
  }

  // Euclidean bound: every weight is at least (length / vmax), so straight-line distance / vmax never overestimates.
  function astar(g, s, t, vmax) {
    var x = g.x, y = g.y, tx = x[t], ty = y[t];
    return search(g, s, t, function (v) { var dx = x[v] - tx, dy = y[v] - ty; return Math.floor(Math.sqrt(dx * dx + dy * dy) / vmax); });
  }

  // ---------------------------------------------------------------- bidirectional Dijkstra
  function bidirectional(g, s, t) {
    var n = g.n, first = g.first, to = g.to, w = g.w;
    var D = [new Uint32Array(n).fill(INF), new Uint32Array(n).fill(INF)], P = [new Int32Array(n).fill(-1), new Int32Array(n).fill(-1)];
    var done = [new Uint8Array(n), new Uint8Array(n)], H = [new Heap(n), new Heap(n)];
    var order = [], side = [], par = [], dk = [], relaxed = 0, mu = INF, peak = 0, mk = 0, mv = -1, mu2 = -1;
    D[0][s] = 0; H[0].update(s, 0); D[1][t] = 0; H[1].update(t, 0);
    while (s !== t && H[0].size > 0 && H[1].size > 0 && H[0].minKey() + H[1].minKey() < mu) {
      if (H[0].size + H[1].size > peak) peak = H[0].size + H[1].size;
      var k = H[0].minKey() <= H[1].minKey() ? 0 : 1, o = 1 - k;
      var v = H[k].pop(), dv = D[k][v];
      done[k][v] = 1; order.push(v); side.push(k); par.push(P[k][v]); dk.push(dv);
      for (var i = first[v], e = first[v + 1]; i < e; i++) {
        var u = to[i], nd = dv + w[i]; relaxed++;
        if (!done[k][u] && nd < D[k][u]) { D[k][u] = nd; P[k][u] = v; H[k].update(u, nd); }
        // v is settled on side k; if u already carries a label of the other side, v-u closes a path
        if (D[o][u] !== INF && nd + D[o][u] < mu) { mu = nd + D[o][u]; mk = k; mv = v; mu2 = u; }
      }
    }
    var path = [];
    if (s === t) { mu = 0; path = [s]; }
    else if (mv >= 0) {
      var a = pathFromParents(P[mk], mk === 0 ? s : t, mv), b = pathFromParents(P[1 - mk], mk === 0 ? t : s, mu2).reverse();
      path = a.concat(b);
      if (mk === 1) path.reverse();
    }
    return { order: Int32Array.from(order), side: Uint8Array.from(side), par: Int32Array.from(par), relaxed: relaxed, peak: peak,
      settled: order.length, d: mu, path: path, meet: mv, dk: Uint32Array.from(dk) };
  }

  // ---------------------------------------------------------------- ALT (A*, landmarks, triangle inequality)
  function buildLandmarks(g, k, seedNode) {
    var n = g.n, L = new Uint32Array(n * k), nodes = [], mind = new Float64Array(n).fill(Infinity);
    var far = function (d) { var b = 0, bv = -1; for (var v = 0; v < n; v++) if (d[v] !== INF && d[v] !== Infinity && d[v] > bv) { bv = d[v]; b = v; } return b; };
    var next = far(dijkstra(g, seedNode || 0).dist);
    for (var i = 0; i < k; i++) {
      nodes.push(next);
      var d = dijkstra(g, next).dist;
      for (var v = 0; v < n; v++) { L[v * k + i] = d[v]; if (d[v] < mind[v]) mind[v] = d[v]; }
      next = far(mind);
    }
    return { k: k, L: L, nodes: nodes };
  }
  function alt(g, s, t, lm) {
    var k = lm.k, L = lm.L, tb = t * k;
    return search(g, s, t, function (v) {
      var best = 0, vb = v * k;
      for (var i = 0; i < k; i++) { var a = L[vb + i], b = L[tb + i], d = a > b ? a - b : b - a; if (d > best) best = d; }
      return best;
    });
  }

  // ---------------------------------------------------------------- contraction hierarchies
  // Preprocessing (run once, offline, by tools/build_data.js). Returns the contraction rank and the upward arcs
  // (tail has the lower rank); mid >= 0 marks a shortcut that replaces the two arcs tail-mid and mid-head.
  function chBuild(g, onProgress) {
    var n = g.n, adj = [], v, i;
    for (v = 0; v < n; v++) adj.push(new Map());
    for (i = 0; i < g.m; i++) {
      var a = g.eu[i], b = g.ev[i], wt = g.ew[i];
      if (a === b) continue;
      if (!adj[a].has(b) || adj[a].get(b).w > wt) { adj[a].set(b, { w: wt, mid: -1 }); adj[b].set(a, { w: wt, mid: -1 }); }
    }
    var contracted = new Uint8Array(n), delNb = new Uint32Array(n), level = new Uint32Array(n), rank = new Uint32Array(n);
    var wd = new Float64Array(n).fill(Infinity), wheap = new Heap(n), touched = [];
    function witness(src, skip, limit, maxSettle) {
      wd[src] = 0; touched.push(src); wheap.update(src, 0);
      var settled = 0;
      while (wheap.size > 0) {
        var x = wheap.pop(), dx = wd[x];
        if (dx > limit || ++settled > maxSettle) break;
        adj[x].forEach(function (arc, y) {
          if (y === skip) return;
          var nd = dx + arc.w;
          if (nd < wd[y]) { if (wd[y] === Infinity) touched.push(y); wd[y] = nd; wheap.update(y, nd); }
        });
      }
    }
    function simulate(v, out, maxSettle) {
      var nb = Array.from(adj[v].entries()), added = 0;
      for (var i = 0; i + 1 < nb.length; i++) {
        var limit = 0, j;
        for (j = i + 1; j < nb.length; j++) limit = Math.max(limit, nb[i][1].w + nb[j][1].w);
        witness(nb[i][0], v, limit, maxSettle);
        for (j = i + 1; j < nb.length; j++) {
          var via = nb[i][1].w + nb[j][1].w;
          if (wd[nb[j][0]] > via) { added++; if (out) out.push([nb[i][0], nb[j][0], via]); }
        }
        for (var q = 0; q < touched.length; q++) wd[touched[q]] = Infinity;
        touched.length = 0; wheap.clear();
      }
      return 4 * (added - nb.length) + 2 * delNb[v] + level[v];
    }
    var prio = new Float64Array(n), pq = [];   // lazy binary heap of [priority, vertex]
    function pqPush(p, v) { pq.push([p, v]); var i = pq.length - 1; while (i > 0) { var par = (i - 1) >> 1; if (pq[par][0] <= pq[i][0]) break; var t = pq[par]; pq[par] = pq[i]; pq[i] = t; i = par; } }
    function pqPop() { var top = pq[0], last = pq.pop(); if (pq.length) { pq[0] = last; var i = 0; for (;;) { var c = 2 * i + 1; if (c >= pq.length) break; if (c + 1 < pq.length && pq[c + 1][0] < pq[c][0]) c++; if (pq[c][0] >= pq[i][0]) break; var t = pq[c]; pq[c] = pq[i]; pq[i] = t; i = c; } } return top; }
    for (v = 0; v < n; v++) { prio[v] = simulate(v, null, 64); pqPush(prio[v], v); }
    var up = [], order = 0, shortcuts = 0;
    while (pq.length) {
      var top = pqPop(); v = top[1];
      if (contracted[v] || top[0] !== prio[v]) continue;
      var sc = [], np = simulate(v, sc, 500);
      if (pq.length && np > pq[0][0]) { prio[v] = np; pqPush(np, v); continue; }
      rank[v] = order++; contracted[v] = 1;
      var nbs = Array.from(adj[v].entries());
      nbs.forEach(function (en) {
        up.push([v, en[0], en[1].w, en[1].mid]);
        adj[en[0]].delete(v); delNb[en[0]]++; level[en[0]] = Math.max(level[en[0]], level[v] + 1);
      });
      sc.forEach(function (s) {
        var cur = adj[s[0]].get(s[1]);
        if (!cur) shortcuts++;
        if (!cur || cur.w > s[2]) { adj[s[0]].set(s[1], { w: s[2], mid: v }); adj[s[1]].set(s[0], { w: s[2], mid: v }); }
      });
      adj[v] = new Map();
      nbs.forEach(function (en) { prio[en[0]] = simulate(en[0], null, 64); pqPush(prio[en[0]], en[0]); });
      if (onProgress && (order & 1023) === 0) onProgress(order / n);
    }
    return { rank: rank, up: up, shortcuts: shortcuts };
  }

  // Upward graph in CSR form from the arc list [tail, head, weight, mid].
  function chLoad(n, rank, tail, head, wt, mid) {
    var m = tail.length, first = new Uint32Array(n + 1), i;
    for (i = 0; i < m; i++) first[tail[i] + 1]++;
    for (i = 0; i < n; i++) first[i + 1] += first[i];
    var to = new Uint32Array(m), w = new Uint32Array(m), md = new Int32Array(m), fill = first.slice(0, n);
    for (i = 0; i < m; i++) { var a = fill[tail[i]]++; to[a] = head[i]; w[a] = wt[i]; md[a] = mid[i]; }
    return { n: n, rank: rank, first: first, to: to, w: w, mid: md, arcs: m };
  }
  function chUnpack(ch, a, b, out) {            // appends the original vertices strictly after a, up to b
    var lo = ch.rank[a] < ch.rank[b] ? a : b, hi = lo === a ? b : a;
    for (var i = ch.first[lo]; i < ch.first[lo + 1]; i++) if (ch.to[i] === hi) {
      if (ch.mid[i] < 0) out.push(b);
      else { chUnpack(ch, a, ch.mid[i], out); chUnpack(ch, ch.mid[i], b, out); }
      return;
    }
    throw new Error('missing arc in hierarchy');
  }
  function chQuery(ch, s, t) {
    var n = ch.n, first = ch.first, to = ch.to, w = ch.w;
    var D = [new Uint32Array(n).fill(INF), new Uint32Array(n).fill(INF)], P = [new Int32Array(n).fill(-1), new Int32Array(n).fill(-1)];
    var H = [new Heap(n), new Heap(n)], order = [], side = [], par = [], dk = [], stalledAt = [], relaxed = 0, mu = INF, meet = -1, k = 1;
    D[0][s] = 0; H[0].update(s, 0); D[1][t] = 0; H[1].update(t, 0);
    while (H[0].size > 0 || H[1].size > 0) {
      if (H[0].size > 0 && H[0].minKey() >= mu) H[0].clear();
      if (H[1].size > 0 && H[1].minKey() >= mu) H[1].clear();
      if (H[0].size === 0 && H[1].size === 0) break;
      k = 1 - k; if (H[k].size === 0) k = 1 - k;
      var v = H[k].pop(), dv = D[k][v], o = 1 - k, i, e = first[v + 1], stalled = false;
      if (D[o][v] !== INF && dv + D[o][v] < mu) { mu = dv + D[o][v]; meet = v; }
      for (i = first[v]; i < e; i++) if (D[k][to[i]] !== INF && D[k][to[i]] + w[i] < dv) { stalled = true; break; }
      order.push(v); side.push(k); par.push(P[k][v]); stalledAt.push(stalled ? 1 : 0); dk.push(dv);
      if (stalled) continue;
      for (i = first[v]; i < e; i++) {
        var u = to[i], nd = dv + w[i]; relaxed++;
        if (nd < D[k][u]) { D[k][u] = nd; P[k][u] = v; H[k].update(u, nd); }
      }
    }
    var path = [];
    if (meet >= 0) {
      var up = pathFromParents(P[0], s, meet), down = pathFromParents(P[1], t, meet).reverse(), chain = up.concat(down.slice(1));
      path = [chain[0]];
      for (var j = 0; j + 1 < chain.length; j++) chUnpack(ch, chain[j], chain[j + 1], path);
    }
    return { order: Int32Array.from(order), side: Uint8Array.from(side), par: Int32Array.from(par), stalled: Uint8Array.from(stalledAt),
      relaxed: relaxed, settled: order.length, d: mu, path: path, meet: meet, dk: Uint32Array.from(dk) };
  }

  // ---------------------------------------------------------------- dynamic shortest path tree (Algorithm 2.3 of the thesis)
  var DOWN = 0xFFFFFFFE;
  function DynamicSPT(g, source) {
    this.g = g; this.source = source; this.w = g.w.slice();
    // the two arcs of every undirected edge
    this.arcA = new Int32Array(g.m).fill(-1); this.arcB = new Int32Array(g.m).fill(-1);
    for (var a = 0; a < 2 * g.m; a++) { var e = g.eid[a]; if (this.arcA[e] < 0) this.arcA[e] = a; else this.arcB[e] = a; }
    this.heap = new Heap(g.n); this.mark = new Uint8Array(g.n);
    this.recompute();
  }
  DynamicSPT.prototype.recompute = function () {
    var g = this.g;
    this.dist = new Uint32Array(g.n).fill(INF); this.parent = new Int32Array(g.n).fill(-1);
    this.dist[this.source] = 0; this.heap.update(this.source, 0);
    return this._propagate([]);
  };
  DynamicSPT.prototype._propagate = function (log) {
    var g = this.g, first = g.first, to = g.to, w = this.w, dist = this.dist, parent = this.parent, heap = this.heap;
    while (heap.size > 0) {
      var v = heap.pop(), dv = dist[v]; log.push(v);
      for (var i = first[v], e = first[v + 1]; i < e; i++) {
        if (w[i] === DOWN) continue;
        var u = to[i], nd = dv + w[i];
        if (nd < dist[u]) { dist[u] = nd; parent[u] = v; heap.update(u, nd); }
      }
    }
    return log;
  };
  DynamicSPT.prototype.isTreeEdge = function (e) {
    var u = this.g.eu[e], v = this.g.ev[e];
    return this.parent[v] === u || this.parent[u] === v;
  };
  // Sets the weight of edge e (DOWN = failure) and repairs the tree. Returns what the repair touched.
  DynamicSPT.prototype.setWeight = function (e, nw) {
    var g = this.g, w = this.w, dist = this.dist, parent = this.parent, heap = this.heap, mark = this.mark;
    var old = w[this.arcA[e]], u = g.eu[e], v = g.ev[e], res = { subtree: [], repaired: [], treeEdge: false };
    w[this.arcA[e]] = nw; w[this.arcB[e]] = nw;
    if (nw === old) return res;
    if (nw < old) {                                  // cost decrease or recovery
      if (nw !== DOWN) {
        if (dist[u] !== INF && dist[u] + nw < dist[v]) { dist[v] = dist[u] + nw; parent[v] = u; heap.update(v, dist[v]); }
        if (dist[v] !== INF && dist[v] + nw < dist[u]) { dist[u] = dist[v] + nw; parent[u] = v; heap.update(u, dist[u]); }
      }
      res.repaired = this._propagate([]);
      return res;
    }
    var r = parent[v] === u ? v : (parent[u] === v ? u : -1);
    if (r < 0) return res;                           // not a tree edge: nothing to do
    res.treeEdge = true;
    var sub = [r], k, i, x; mark[r] = 1;
    for (k = 0; k < sub.length; k++) {               // 1. collect the subtree below the edge
      x = sub[k];
      for (i = g.first[x]; i < g.first[x + 1]; i++) { var y = g.to[i]; if (!mark[y] && parent[y] === x) { mark[y] = 1; sub.push(y); } }
    }
    for (k = 0; k < sub.length; k++) { dist[sub[k]] = INF; parent[sub[k]] = -1; }
    for (k = 0; k < sub.length; k++) {               // 2. re-attach through neighbours outside the subtree
      x = sub[k];
      for (i = g.first[x]; i < g.first[x + 1]; i++) {
        var z = g.to[i];
        if (w[i] === DOWN || mark[z] || dist[z] === INF) continue;
        if (dist[z] + w[i] < dist[x]) { dist[x] = dist[z] + w[i]; parent[x] = z; }
      }
      if (dist[x] !== INF) heap.update(x, dist[x]);
    }
    for (k = 0; k < sub.length; k++) mark[sub[k]] = 0;
    res.subtree = sub;
    res.repaired = this._propagate([]);              // 3. Dijkstra restricted to the subtree
    return res;
  };

  // ---------------------------------------------------------------- synthetic networks
  function rng(seed) { var s = seed >>> 0; return function () { s = (s + 0x6D2B79F5) | 0; var t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  function largestComponent(n, eu, ev) {
    var first = new Uint32Array(n + 1), i; for (i = 0; i < eu.length; i++) { first[eu[i] + 1]++; first[ev[i] + 1]++; }
    for (i = 0; i < n; i++) first[i + 1] += first[i];
    var to = new Uint32Array(2 * eu.length), fill = first.slice(0, n);
    for (i = 0; i < eu.length; i++) { to[fill[eu[i]]++] = ev[i]; to[fill[ev[i]]++] = eu[i]; }
    var comp = new Int32Array(n).fill(-1), best = -1, bestSize = 0, c = 0;
    for (var s = 0; s < n; s++) {
      if (comp[s] >= 0) continue;
      var stack = [s], size = 0; comp[s] = c;
      while (stack.length) { var v = stack.pop(); size++; for (i = first[v]; i < first[v + 1]; i++) if (comp[to[i]] < 0) { comp[to[i]] = c; stack.push(to[i]); } }
      if (size > bestSize) { bestSize = size; best = c; } c++;
    }
    var id = new Int32Array(n).fill(-1), k = 0; for (i = 0; i < n; i++) if (comp[i] === best) id[i] = k++;
    return { id: id, n: k };
  }
  function finish(n, E, x, y) {                       // E: [u, v, w]; keeps the largest component
    var eu = E.map(function (e) { return e[0]; }), ev = E.map(function (e) { return e[1]; });
    var lc = largestComponent(n, eu, ev), nx = new Float32Array(lc.n), ny = new Float32Array(lc.n), U = [], V = [], W = [];
    for (var i = 0; i < n; i++) if (lc.id[i] >= 0) { nx[lc.id[i]] = x[i]; ny[lc.id[i]] = y[i]; }
    E.forEach(function (e) { if (lc.id[e[0]] >= 0 && lc.id[e[1]] >= 0) { U.push(lc.id[e[0]]); V.push(lc.id[e[1]]); W.push(e[2]); } });
    return makeGraph(lc.n, Uint32Array.from(U), Uint32Array.from(V), Uint32Array.from(W), nx, ny);
  }
  // Random geometric graph: points in the unit square joined when closer than r; weight = distance.
  function genGeometric(n, avgDeg, seed) {
    var R = rng(seed), x = new Float32Array(n), y = new Float32Array(n), r = Math.sqrt(avgDeg / (Math.PI * n)), cells = Math.max(1, Math.floor(1 / r));
    var bucket = [], i, E = [];
    for (i = 0; i < cells * cells; i++) bucket.push([]);
    for (i = 0; i < n; i++) { x[i] = R(); y[i] = R(); bucket[Math.min(cells - 1, Math.floor(y[i] * cells)) * cells + Math.min(cells - 1, Math.floor(x[i] * cells))].push(i); }
    for (i = 0; i < n; i++) {
      var cx = Math.min(cells - 1, Math.floor(x[i] * cells)), cy = Math.min(cells - 1, Math.floor(y[i] * cells));
      for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) {
        var bx = cx + dx, by = cy + dy; if (bx < 0 || by < 0 || bx >= cells || by >= cells) continue;
        bucket[by * cells + bx].forEach(function (j) { if (j <= i) return; var d = Math.hypot(x[i] - x[j], y[i] - y[j]); if (d <= r) E.push([i, j, Math.max(1, Math.ceil(d * 100000))]); });
      }
    }
    return finish(n, E, x, y);
  }
  // Small-world random graph G(n, m): vertices are scattered at random, links ignore geometry, weights are random.
  function genRandom(n, m, seed) {
    var R = rng(seed), x = new Float32Array(n), y = new Float32Array(n), E = [], seen = new Set(), i;
    for (i = 0; i < n; i++) { x[i] = R(); y[i] = R(); }
    while (E.length < m) { var a = Math.floor(R() * n), b = Math.floor(R() * n); if (a === b) continue; var key = a < b ? a * n + b : b * n + a; if (seen.has(key)) continue; seen.add(key); E.push([a, b, 1 + Math.floor(R() * 1000)]); }
    return finish(n, E, x, y);
  }
  function genGrid(W, H, seed) {
    var R = rng(seed), n = W * H, x = new Float32Array(n), y = new Float32Array(n), E = [];
    for (var r = 0; r < H; r++) for (var c = 0; c < W; c++) {
      var v = r * W + c; x[v] = (c + 0.5) / W; y[v] = (r + 0.5) / H;
      if (c + 1 < W) E.push([v, v + 1, 1 + Math.floor(R() * 1000)]);
      if (r + 1 < H) E.push([v, v + W, 1 + Math.floor(R() * 1000)]);
    }
    return finish(n, E, x, y);
  }

  root.SP = {
    INF: INF, DOWN: DOWN, makeGraph: makeGraph, Heap: Heap, dijkstra: dijkstra, relaxTrace: relaxTrace, astar: astar, bidirectional: bidirectional,
    buildLandmarks: buildLandmarks, alt: alt, chBuild: chBuild, chLoad: chLoad, chQuery: chQuery, DynamicSPT: DynamicSPT,
    genGeometric: genGeometric, genRandom: genRandom, genGrid: genGrid, rng: rng
  };
})(typeof window !== 'undefined' ? window : globalThis);
