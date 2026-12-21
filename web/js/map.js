/* Network loading and map drawing.
 * NET.astana()  - the street network of Astana with its contraction hierarchy
 * NET.small()   - the small-world comparison graph
 * new MapView(container, net) - three stacked canvases (roads / search / route) plus HTML pins */
(function () {
  'use strict';
  var SP = window.SP, D = window.SP_DATA || {};

  function dec(b64, T) {
    var bin = atob(b64), u8 = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    return new T(u8.buffer);
  }
  var css = getComputedStyle(document.documentElement);
  function v(name) { return css.getPropertyValue(name).trim(); }
  var THEME = {
    sheet: v('--sheet'), ink: v('--ink'), ink2: v('--ink-2'), rule: v('--rule'), route: v('--route'), counter: v('--counter'), water: v('--water'),
    tint: [1, 2, 3, 4, 5, 6].map(function (i) { return v('--tint-' + i); }), amber: [1, 2, 3].map(function (i) { return v('--amber-' + i); })
  };

  // ---------------------------------------------------------------- networks
  var cache = {};
  function astana() {
    if (cache.astana) return cache.astana;
    var a = D.astana, nx = dec(a.nx, Uint16Array), ny = dec(a.ny, Uint16Array);
    var g = SP.makeGraph(a.n, Uint32Array.from(dec(a.eu, Uint16Array)), Uint32Array.from(dec(a.ev, Uint16Array)),
      Uint32Array.from(dec(a.ew, Uint16Array)), Float32Array.from(nx), Float32Array.from(ny));
    var net = {
      id: 'astana', g: g, view: a.view, vmax: a.vmax, places: a.places, water: a.water, band: 1800 /* 3 min in 0.1 s */, roads: true,
      ecls: dec(a.ecls, Uint8Array), elen: dec(a.elen, Uint16Array), goff: dec(a.goff, Uint32Array), gxy: dec(a.gxy, Uint16Array),
      ch: SP.chLoad(a.n, dec(a.chRank, Uint16Array), dec(a.chTail, Uint16Array), dec(a.chHead, Uint16Array), dec(a.chW, Uint32Array), dec(a.chMid, Int32Array)),
      meta: a
    };
    return (cache.astana = net);
  }
  function small() {
    if (cache.small) return cache.small;
    var a = D.smallworld, n = a.n, eu = Uint32Array.from(dec(a.eu, Uint16Array)), ev = Uint32Array.from(dec(a.ev, Uint16Array));
    var g = SP.makeGraph(n, eu, ev, Uint32Array.from(dec(a.ew, Uint16Array)), Float32Array.from(a.x), Float32Array.from(a.y));
    var goff = new Uint32Array(g.m + 1), gxy = new Uint16Array(4 * g.m);
    for (var i = 0; i < g.m; i++) { goff[i + 1] = 2 * (i + 1); gxy[4 * i] = a.x[eu[i]]; gxy[4 * i + 1] = a.y[eu[i]]; gxy[4 * i + 2] = a.x[ev[i]]; gxy[4 * i + 3] = a.y[ev[i]]; }
    var net = {
      id: 'small', g: g, view: [0, 0, 10000, 10000], vmax: 0, places: [], water: null, band: 0, roads: false,
      ecls: new Uint8Array(g.m).fill(4), elen: null, goff: goff, gxy: gxy,
      ch: SP.chLoad(n, dec(a.chRank, Uint16Array), dec(a.chTail, Uint16Array), dec(a.chHead, Uint16Array), dec(a.chW, Uint32Array), dec(a.chMid, Int32Array)),
      meta: a
    };
    return (cache.small = net);
  }
  function landmarks(net) { return net.lm || (net.lm = SP.buildLandmarks(net.g, 16, 0)); }
  function edgeBetween(net, a, b) {              // cheapest edge joining a and b, or -1
    var g = net.g, best = -1, bw = Infinity;
    for (var i = g.first[a]; i < g.first[a + 1]; i++) if (g.to[i] === b && g.w[i] < bw) { bw = g.w[i]; best = g.eid[i]; }
    return best;
  }
  function chIsShortcut(net, a, b) {
    var ch = net.ch, lo = ch.rank[a] < ch.rank[b] ? a : b, hi = lo === a ? b : a;
    for (var i = ch.first[lo]; i < ch.first[lo + 1]; i++) if (ch.to[i] === hi) return ch.mid[i] >= 0;
    return true;
  }
  function pathKm(net, path) {
    if (!net.elen) return 0;
    var s = 0; for (var i = 0; i + 1 < path.length; i++) { var e = edgeBetween(net, path[i], path[i + 1]); if (e >= 0) s += net.elen[e]; }
    return s / 1000;
  }

  // ---------------------------------------------------------------- map view
  function MapView(el, net, opts) {
    this.el = el; this.net = net; this.opts = opts || {};
    this.layers = ['base', 'ink', 'top'].map(function (name) { var c = document.createElement('canvas'); c.setAttribute('aria-hidden', 'true'); el.appendChild(c); return c; });
    this.base = this.layers[0].getContext('2d'); this.ink = this.layers[1].getContext('2d'); this.top = this.layers[2].getContext('2d');
    this.pins = {}; this.onRedraw = null;
    var self = this;
    if (window.ResizeObserver) new ResizeObserver(function () { self.resize(); }).observe(el);
    this.resize();
  }
  MapView.prototype.setNet = function (net) { this.net = net; this.clearPins(); this.resize(true); };
  MapView.prototype.resize = function (force) {
    var w = this.el.clientWidth, h = this.el.clientHeight;
    if (!w || !h) return;
    if (!force && w === this.w && h === this.h) return;
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.w = w; this.h = h; this.dpr = dpr;
    this.layers.forEach(function (c) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); });
    [this.base, this.ink, this.top].forEach(function (ctx) { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.lineCap = 'round'; ctx.lineJoin = 'round'; });
    var vw = this.net.view, pad = this.opts.pad === undefined ? 10 : this.opts.pad, sx = (w - 2 * pad) / (vw[2] - vw[0]), sy = (h - 2 * pad) / (vw[3] - vw[1]);
    this.s = this.opts.cover ? Math.max(sx, sy) : Math.min(sx, sy);
    this.ox = (w - (vw[2] - vw[0]) * this.s) / 2 - vw[0] * this.s; this.oy = (h - (vw[3] - vw[1]) * this.s) / 2 - vw[1] * this.s;
    this.drawBase();
    for (var id in this.pins) this._place(this.pins[id]);
    if (this.onRedraw) this.onRedraw();
  };
  MapView.prototype.X = function (x) { return x * this.s + this.ox; };
  MapView.prototype.Y = function (y) { return y * this.s + this.oy; };
  MapView.prototype.trace = function (ctx, e, reverse) {      // adds the polyline of edge e to the current path
    var net = this.net, a = net.goff[e], b = net.goff[e + 1], gxy = net.gxy, s = this.s, ox = this.ox, oy = this.oy, i;
    if (!reverse) { ctx.moveTo(gxy[2 * a] * s + ox, gxy[2 * a + 1] * s + oy); for (i = a + 1; i < b; i++) ctx.lineTo(gxy[2 * i] * s + ox, gxy[2 * i + 1] * s + oy); }
    else { ctx.moveTo(gxy[2 * b - 2] * s + ox, gxy[2 * b - 1] * s + oy); for (i = b - 2; i >= a; i--) ctx.lineTo(gxy[2 * i] * s + ox, gxy[2 * i + 1] * s + oy); }
  };
  MapView.prototype.drawBase = function () {
    var ctx = this.base, net = this.net, g = net.g, self = this, e, c;
    ctx.fillStyle = THEME.sheet; ctx.fillRect(0, 0, this.w, this.h);
    if (net.water) {
      ctx.fillStyle = THEME.water; ctx.strokeStyle = THEME.water;
      net.water.polys.forEach(function (p) { ctx.beginPath(); for (var i = 0; i < p.length; i += 2) ctx[i ? 'lineTo' : 'moveTo'](self.X(p[i]), self.Y(p[i + 1])); ctx.closePath(); ctx.fill(); });
      ctx.lineWidth = Math.max(2.2, 90 * this.s);
      net.water.lines.forEach(function (p) { ctx.beginPath(); for (var i = 0; i < p.length; i += 2) ctx[i ? 'lineTo' : 'moveTo'](self.X(p[i]), self.Y(p[i + 1])); ctx.stroke(); });
    }
    var k = Math.max(0.55, Math.min(1.5, this.w / 620));
    var widths = net.roads ? [1.7, 1.35, 1.0, 0.75, 0.5] : [0, 0, 0, 0, 0.45], alphas = net.roads ? [0.8, 0.7, 0.55, 0.42, 0.3] : [0, 0, 0, 0, 0.16];
    ctx.strokeStyle = THEME.ink;
    for (c = 4; c >= 0; c--) {
      if (!widths[c]) continue;
      ctx.globalAlpha = alphas[c]; ctx.lineWidth = widths[c] * k; ctx.beginPath();
      for (e = 0; e < g.m; e++) if (net.ecls[e] === c) this.trace(ctx, e);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;
    if (!net.roads) {                       // vertices of the abstract graph
      ctx.fillStyle = THEME.ink; ctx.globalAlpha = 0.35;
      for (var u = 0; u < g.n; u++) ctx.fillRect(this.X(g.x[u]) - 0.8, this.Y(g.y[u]) - 0.8, 1.6, 1.6);
      ctx.globalAlpha = 1;
    }
  };
  MapView.prototype.clear = function (which) { (which ? [this[which]] : [this.ink, this.top]).forEach(function (c) { c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, c.canvas.width, c.canvas.height); c.restore(); }); };
  MapView.prototype.lineW = function (base) { return base * Math.max(0.7, Math.min(1.35, this.w / 560)); };
  // one settled vertex: the tree link parent-vertex, tinted by its distance band
  MapView.prototype.paintLink = function (ctx, p, u, color, width, chord) {
    ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath();
    var e = chord ? -1 : edgeBetween(this.net, p, u);
    if (e >= 0) this.trace(ctx, e); else { ctx.moveTo(this.X(this.net.g.x[p]), this.Y(this.net.g.y[p])); ctx.lineTo(this.X(this.net.g.x[u]), this.Y(this.net.g.y[u])); }
    ctx.stroke();
  };
  MapView.prototype.dot = function (ctx, u, r, color) { ctx.fillStyle = color; ctx.beginPath(); ctx.arc(this.X(this.net.g.x[u]), this.Y(this.net.g.y[u]), r, 0, 6.2832); ctx.fill(); };
  MapView.prototype.pathPoints = function (path) {         // screen polyline of a vertex path, following road geometry
    var pts = [], net = this.net, g = net.g, i, j;
    for (i = 0; i + 1 < path.length; i++) {
      var e = edgeBetween(net, path[i], path[i + 1]);
      if (e < 0) { pts.push([this.X(g.x[path[i]]), this.Y(g.y[path[i]])], [this.X(g.x[path[i + 1]]), this.Y(g.y[path[i + 1]])]); continue; }
      var a = net.goff[e], b = net.goff[e + 1], fwd = g.eu[e] === path[i];
      if (fwd) for (j = a; j < b; j++) pts.push([this.X(net.gxy[2 * j]), this.Y(net.gxy[2 * j + 1])]);
      else for (j = b - 1; j >= a; j--) pts.push([this.X(net.gxy[2 * j]), this.Y(net.gxy[2 * j + 1])]);
    }
    return pts;
  };
  MapView.prototype.drawRoute = function (pts, frac) {     // frac in [0,1]: how much of the route is drawn
    var ctx = this.top, total = 0, i, len = [];
    for (i = 1; i < pts.length; i++) { len.push(Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); total += len[i - 1]; }
    var want = total * Math.max(0, Math.min(1, frac)), self = this;
    function stroke(color, width) {
      var left = want; ctx.strokeStyle = color; ctx.lineWidth = width; ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (var k = 1; k < pts.length && left > 0; k++) {
        if (len[k - 1] <= left) { ctx.lineTo(pts[k][0], pts[k][1]); left -= len[k - 1]; }
        else { var t = left / len[k - 1]; ctx.lineTo(pts[k - 1][0] + (pts[k][0] - pts[k - 1][0]) * t, pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * t); left = 0; }
      }
      ctx.stroke();
    }
    if (pts.length < 2) return;
    stroke(THEME.sheet, self.lineW(6.5)); stroke(THEME.route, self.lineW(3.2));
  };
  MapView.prototype.pick = function (clientX, clientY) {   // nearest vertex to a pointer position
    var r = this.el.getBoundingClientRect(), x = (clientX - r.left - this.ox) / this.s, y = (clientY - r.top - this.oy) / this.s, g = this.net.g, best = 0, bd = Infinity;
    for (var u = 0; u < g.n; u++) { var d = (g.x[u] - x) * (g.x[u] - x) + (g.y[u] - y) * (g.y[u] - y); if (d < bd) { bd = d; best = u; } }
    return best;
  };
  MapView.prototype.pickEdge = function (clientX, clientY) {
    var r = this.el.getBoundingClientRect(), x = (clientX - r.left - this.ox) / this.s, y = (clientY - r.top - this.oy) / this.s, net = this.net, best = -1, bd = Infinity;
    for (var e = 0; e < net.g.m; e++) for (var j = net.goff[e]; j + 1 < net.goff[e + 1]; j++) {
      var ax = net.gxy[2 * j], ay = net.gxy[2 * j + 1], bx = net.gxy[2 * j + 2], by = net.gxy[2 * j + 3], dx = bx - ax, dy = by - ay, l2 = dx * dx + dy * dy;
      var t = l2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l2)) : 0, d = (ax + t * dx - x) * (ax + t * dx - x) + (ay + t * dy - y) * (ay + t * dy - y);
      if (d < bd) { bd = d; best = e; }
    }
    return best;
  };
  MapView.prototype.edgeMid = function (e) { var net = this.net, j = (net.goff[e] + net.goff[e + 1] - 1) >> 1; return [(net.gxy[2 * j] + net.gxy[2 * j + 2]) / 2, (net.gxy[2 * j + 1] + net.gxy[2 * j + 3]) / 2]; };
  MapView.prototype._place = function (p) { p.el.style.left = this.X(p.x) + 'px'; p.el.style.top = this.Y(p.y) + 'px'; p.el.classList.toggle('pin--left', this.X(p.x) > this.w * 0.62); };
  MapView.prototype.pin = function (id, x, y, kind, label) {
    var p = this.pins[id];
    if (!p) { p = this.pins[id] = { el: document.createElement('div') }; this.el.appendChild(p.el); }
    p.x = x; p.y = y; p.el.className = 'pin pin--' + kind; p.el.innerHTML = '<i></i>' + (label ? '<b></b>' : '');
    if (label) p.el.querySelector('b').textContent = label;
    this._place(p);
  };
  MapView.prototype.pinNode = function (id, u, kind, label) { this.pin(id, this.net.g.x[u], this.net.g.y[u], kind, label); };
  MapView.prototype.unpin = function (id) { if (this.pins[id]) { this.pins[id].el.remove(); delete this.pins[id]; } };
  MapView.prototype.clearPins = function () { for (var id in this.pins) this.pins[id].el.remove(); this.pins = {}; };

  // ---------------------------------------------------------------- traces: one format for all algorithms
  // { order, par, dk, side|null, chords(bool), path, d, settled }
  function normalise(net, kind, res) {
    var t = { kind: kind, order: res.order, path: res.path, d: res.d, settled: res.settled, relaxed: res.relaxed, side: res.side || null, chords: kind === 'ch', raw: res };
    if (res.par) { t.par = res.par; t.dk = res.dk; }
    else { var n = res.order.length; t.par = new Int32Array(n); t.dk = new Uint32Array(n); for (var i = 0; i < n; i++) { t.par[i] = res.parent[res.order[i]]; t.dk[i] = res.dist[res.order[i]]; } }
    var mx = 1; for (var j = 0; j < t.dk.length; j++) if (t.dk[j] > mx && t.dk[j] !== SP.INF) mx = t.dk[j];
    t.band = net.band || Math.ceil(mx / 5.5);
    return t;
  }
  function run(net, kind, s, t) {
    var g = net.g;
    if (kind === 'dijkstra') return normalise(net, kind, SP.dijkstra(g, s, t));
    if (kind === 'bidirectional') return normalise(net, kind, SP.bidirectional(g, s, t));
    if (kind === 'astar') return normalise(net, kind, SP.astar(g, s, t, net.vmax));
    if (kind === 'alt') return normalise(net, kind, SP.alt(g, s, t, landmarks(net)));
    if (kind === 'ch') return normalise(net, kind, SP.chQuery(net.ch, s, t));
    throw new Error(kind);
  }
  // paints settle steps [from, to) of a trace on the search layer
  MapView.prototype.paintTrace = function (tr, from, to) {
    var ctx = this.ink, net = this.net, w = this.lineW(tr.chords ? 1.5 : (net.roads ? 2.3 : 1.1));
    ctx.globalAlpha = net.roads || tr.chords ? 1 : 0.6;
    for (var i = from; i < to; i++) {
      var u = tr.order[i], p = tr.par[i], b = Math.min(5, Math.floor(tr.dk[i] / tr.band));
      var color = tr.side && tr.side[i] === 1 ? THEME.amber[Math.min(2, b >> 1)] : THEME.tint[b];
      if (p >= 0) this.paintLink(ctx, p, u, tr.chords ? (tr.side[i] === 1 ? THEME.amber[2] : THEME.tint[4]) : color, w, tr.chords && chIsShortcut(net, p, u));
      if (tr.chords) this.dot(ctx, u, this.lineW(2.4), tr.side[i] === 1 ? THEME.counter : THEME.tint[5]);
      else if (!net.roads) this.dot(ctx, u, this.lineW(1.7), color);
    }
    ctx.globalAlpha = 1;
  };

  function fmtTime(units) { var s = Math.round(units / 10), m = Math.floor(s / 60); return m + ' min ' + String(s % 60).padStart(2, '0') + ' s'; }
  function fmtInt(n) { return Math.round(n).toLocaleString('en-US'); }

  window.NET = { astana: astana, small: small, landmarks: landmarks, edgeBetween: edgeBetween, pathKm: pathKm, run: run, THEME: THEME, fmtTime: fmtTime, fmtInt: fmtInt };
  window.MapView = MapView;
})();
