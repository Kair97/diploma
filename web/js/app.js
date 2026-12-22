/* Page behaviour: hero map, the race, the relaxation explainer, the frontier demo, link failures, charts, reference list.
 * Motion rules: every demo owns one requestAnimationFrame loop that stops when nothing moves; only the top canvas
 * of a map is cleared per frame; with prefers-reduced-motion (`still`) every demo shows its final state at once. */
(function () {
  'use strict';
  var SP = window.SP, NET = window.NET, T = NET.THEME, R = (window.SP_DATA || {}).results, fmtInt = NET.fmtInt, fmtTime = NET.fmtTime;
  var $ = function (s, el) { return (el || document).querySelector(s); }, $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var canTween = !still && typeof Element !== 'undefined' && 'animate' in Element.prototype;
  var FRONT = 260;                                        // ms a settled link stays visible in the moving front
  var EASE = 'cubic-bezier(.2, .7, .2, 1)', SETTLE = 'cubic-bezier(.3, 1.35, .5, 1)';
  function clamp01(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
  function easeOut(t) { return 1 - Math.pow(1 - t, 3); }
  function easeInOut(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function onVisible(el, cb) {
    if (!('IntersectionObserver' in window)) { cb(); return; }
    var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); cb(); } }, { threshold: 0.15 });
    io.observe(el);
  }
  function sig(x) { if (x <= 0) return '0'; var k = Math.floor(Math.log10(x)), v = Number(x.toPrecision(2)); return v >= 10 ? fmtInt(v) : v.toFixed(Math.max(0, 1 - k)); }
  function pathTo(parent, s, t) { var p = []; for (var v = t; v !== -1; v = parent[v]) { p.push(v); if (v === s) break; } return p.reverse(); }
  function press(a, b) { a.setAttribute('aria-pressed', 'true'); b.setAttribute('aria-pressed', 'false'); }
  function svg(tag, attrs, parent) { var e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
  // results of the demos are spoken once, when they are final; the visible readouts change every frame and stay silent
  var srEl = $('#sr-status');
  function announce(text) { if (srEl) srEl.textContent = text; }
  function plain(html) { var d = document.createElement('div'); d.innerHTML = html; return d.textContent.replace(/\s+/g, ' ').trim(); }
  // keeps the moving front of a search: [[time, settled count], ...] of the frames younger than FRONT
  function markFront(marks, now, count) {
    if (!marks.length || marks[marks.length - 1][1] !== count) marks.push([now, count]);
    while (marks.length > 1 && now - marks[1][0] >= FRONT) marks.shift();
  }
  var tipEl = $('#tip');
  function tip(el, text) {
    el.addEventListener('pointerenter', function (ev) { tipEl.textContent = text; tipEl.style.left = ev.clientX + 'px'; tipEl.style.top = ev.clientY + 'px'; tipEl.classList.add('on'); });
    el.addEventListener('pointermove', function (ev) { tipEl.style.left = ev.clientX + 'px'; tipEl.style.top = ev.clientY + 'px'; });
    el.addEventListener('pointerleave', function () { tipEl.classList.remove('on'); });
    // the same value for keyboard and screen-reader users
    el.setAttribute('tabindex', '0'); el.setAttribute('role', 'img'); el.setAttribute('aria-label', text);
    el.addEventListener('focus', function () { var r = el.getBoundingClientRect(); tipEl.textContent = text; tipEl.style.left = (r.left + r.width / 2) + 'px'; tipEl.style.top = r.top + 'px'; tipEl.classList.add('on'); });
    el.addEventListener('blur', function () { tipEl.classList.remove('on'); });
  }

  // ------------------------------------------------------------------ numbers taken from the thesis results
  var NAMES = { 'NY-d': 'New York', 'BAY-d': 'Bay Area', 'COL-d': 'Colorado', 'FLA-d': 'Florida', 'NY-t': 'New York, time', 'BAY-t': 'Bay Area, time', 'COL-t': 'Colorado, time',
    'FLA-t': 'Florida, time', 'GRID-1000x1000': 'Grid', 'GRID-512x512': 'Grid 512²', 'GNM-1M': 'Random G(n,m)', 'BA-1M': 'Scale-free', 'RGG-1M': 'Geometric',
    'RGG-256k': 'Geometric 262k', 'BA-16k': 'Scale-free 16k', 'GNM-16k': 'Random 16k', 'BA-256k': 'Scale-free 262k', 'GNM-256k': 'Random 262k', 'SKITTER': 'Internet routers', 'CAIDA-AS': 'Internet AS graph' };
  function fillValues() {
    var A = window.SP_DATA.astana, S = window.SP_DATA.smallworld, V = {};
    V.astanaSize = fmtInt(A.n) + ' crossings · ' + fmtInt(A.m) + ' road sections'; V.astanaN = fmtInt(A.n) + ' vertices'; V.smallN = fmtInt(S.n) + ' vertices';
    V.refs = String((window.SP_DATA.refs || []).length || 81);
    V.osmDate = new Date(A.osmTimestamp).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    if (R) {
      var road = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'NY-t', 'BAY-t', 'COL-t', 'FLA-t'], ch = road.map(function (g) { return R.p2p[g].algos.ch.speedup; });
      var DL = R.dynamic_large || {}, dyn = Object.keys(DL).map(function (g) { return DL[g].speedup; });
      var sc = R.scale.gnm.dijkstra_binary, ks = Object.keys(sc).map(Number).sort(function (a, b) { return a - b; });
      V.flaChScan = fmtInt(R.p2p['FLA-d'].algos.ch.settled); V.flaDijScan = fmtInt(R.p2p['FLA-d'].algos.dijkstra.settled); V.flaChSpeed = sig(R.p2p['FLA-d'].algos.ch.speedup);
      V.chLo = sig(Math.min.apply(null, ch)); V.chHi = sig(Math.max.apply(null, ch));
      // until results.js carries dynamic_large the figures written in the page stay as they are
      if (dyn.length) { V.dynLo = sig(Math.min.apply(null, dyn)); V.dynHi = sig(Math.max.apply(null, dyn)); }
      V.flaPeak = fmtInt(R.queue['FLA-d'].peak_median); V.gnmPeakPct = Math.round(100 * R.queue['GNM-1M'].peak_frac);
      V.gnmRadix = (R.sssp['GNM-1M'].dijkstra_binary.ms / R.sssp['GNM-1M'].dijkstra_radix.ms).toFixed(1);
      V.scaleFactor = Math.round(sc[ks[ks.length - 1]].ns_per_arc / sc[ks[0]].ns_per_arc);
    }
    $$('[data-v]').forEach(function (el) { var k = el.getAttribute('data-v'); if (V[k] !== undefined) el.textContent = V[k]; });
    var site = window.SITE || {};
    $$('[data-site]').forEach(function (el) { var k = el.getAttribute('data-site'), val = site[k]; if (val) el.textContent = Array.isArray(val) ? val.join(', ') : val; });
  }

  // ------------------------------------------------------------------ hero: the sheet is inked, the search spreads, a route is driven
  function hero() {
    var net = NET.astana(), g = net.g, view = new MapView($('#hero-map'), net, { pad: 4, cover: true });
    var places = net.places, start = places[0].node, startName = places[0].name, dest = -1, destName = '', mode = 'to';
    var tree, tr, n = 0, shown = 0, raf = 0, tour = 0, tourIdx = 0, tourOn = false, touched = false, onScreen = true;
    var intro = null;            // { key, sorted, t0, dur, count } while the roads are drawn
    var sp = null;               // { t0, dur, then } while the search spreads
    var route = null;            // { path, pts, cum, km, t0, dur, frac }
    var marks = [], opening = false, out = $('#hero-readout'), lastText = '';
    $('#hero-ramp').innerHTML = T.tint.map(function (c) { return '<i style="background:' + c + '"></i>'; }).join('');
    function compute() {
      tree = SP.dijkstra(g, start); n = tree.order.length;
      tr = { order: tree.order, par: new Int32Array(n), dk: new Uint32Array(n), side: null, chords: false, band: net.band };
      for (var i = 0; i < n; i++) { tr.par[i] = tree.parent[tree.order[i]]; tr.dk[i] = tree.dist[tree.order[i]]; }
    }
    // the readout follows the vehicle: time from the labels of the crossings it has passed, length from the share of the route driven
    function routeText() {
      var path = route.path, e = route.frac >= 1 ? 1 : easeInOut(route.frac), k = path.length - 1, d = tree.dist[dest];
      if (e < 1 && path.length > 1) {
        k = 0; while (k + 2 < route.cum.length && route.cum[k + 1] <= e) k++;
        var c0 = route.cum[k], c1 = route.cum[k + 1], d0 = tree.dist[path[k]];
        d = d0 + (tree.dist[path[k + 1]] - d0) * (c1 > c0 ? (e - c0) / (c1 - c0) : 0);
      }
      return '<strong>' + startName + ' → ' + destName + '</strong> &nbsp; ' + fmtTime(d) + ' &nbsp; ' + (route.km * e).toFixed(1) + ' km &nbsp; ' + k + ' road sections';
    }
    function readout() {
      var text = intro ? 'Drawing the street network: ' + fmtInt(intro.count) + ' of ' + fmtInt(g.m) + ' road sections.'
        : (route ? routeText() : 'Travel times from <strong>' + startName + '</strong> to every crossing: ' + fmtInt(shown) + ' of ' + fmtInt(g.n) + ' settled.');
      if (text !== lastText) { out.innerHTML = text; lastText = text; }
    }
    function drawTop(now) {
      var live = false;
      view.clear('top');
      if (marks.length > 1) { view.paintFront(tr, marks, now, FRONT); live = true; }
      if (route) {
        if (route.t0 < 0) route.t0 = now;
        route.frac = route.dur ? clamp01((now - route.t0) / route.dur) : 1;
        var head = view.drawRoute(route.pts, easeInOut(route.frac));
        if (route.frac < 1) { view.drawHead(head); live = true; }
      }
      return live;
    }
    function frame(now) {
      raf = 0;
      var live = false;
      if (intro) {
        if (intro.t0 < 0) intro.t0 = now;
        var p = clamp01((now - intro.t0) / intro.dur), lo = 0, hi = intro.sorted.length;
        while (lo < hi) { var mid = (lo + hi) >> 1; if (intro.sorted[mid] <= p) lo = mid + 1; else hi = mid; }
        intro.count = lo; view.setReveal(intro.key, p); live = true;
        if (p >= 1) { intro = null; view.setReveal(null); spread(3200, startTour); }
      }
      if (sp) {
        if (sp.t0 < 0) sp.t0 = now;
        var want = Math.min(n, Math.floor(n * Math.pow((now - sp.t0) / sp.dur, 1.15)));
        if (want > shown) { view.paintTrace(tr, shown, want); shown = want; }
        markFront(marks, now, shown); live = true;
        if (shown >= n) { var then = sp.then; sp = null; if (then) then(); }
      } else if (marks.length) { markFront(marks, now, shown); if (marks.length < 2) marks.length = 0; }
      if (drawTop(now)) live = true;
      readout();
      if (opening && route && route.frac >= 1) endOpening();
      if (live && !raf) raf = requestAnimationFrame(frame);
    }
    function kick() { if (!raf) raf = requestAnimationFrame(frame); }
    view.onRedraw = function () {
      if (!tr) return;
      view.clear(); view.paintTrace(tr, 0, shown); marks.length = 0;
      if (route) { route.pts = view.pathPoints(route.path); view.drawRoute(route.pts, easeInOut(route.frac)); }
    };
    function setDest(node, name, instant) {
      dest = node; destName = name; view.pinNode('to', node, 'to', name);
      if (tree.dist[node] === SP.INF) { route = null; kick(); return; }
      var path = pathTo(tree.parent, start, node), pts = view.pathPoints(path), cum = [0], acc = 0, j = 1, i;
      for (i = 1; i < pts.length; i++) {
        acc += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
        while (j < pts.stops.length && pts.stops[j] === i) { cum.push(acc); j++; }
      }
      route = { path: path, pts: pts, cum: cum.map(function (c) { return acc ? c / acc : 1; }), km: NET.pathKm(net, path), t0: -1, frac: 0,
        dur: still || instant ? 0 : Math.max(650, Math.min(1150, 480 + acc * 0.9)) };
      if (touched) announce(startName + ' to ' + destName + ': ' + fmtTime(tree.dist[node]) + ', ' + route.km.toFixed(1) + ' km, ' + (path.length - 1) + ' road sections.');
      kick();
    }
    function nearestPlace(node) { var best = null, bd = 900; places.forEach(function (p) { var d = Math.hypot(g.x[p.node] - g.x[node], g.y[p.node] - g.y[node]); if (d < bd) { bd = d; best = p; } }); return best; }
    function spread(ms, then) {
      shown = 0; route = null; dest = -1; marks.length = 0; view.clear(); view.unpin('to');
      view.pinNode('from', start, 'from', startName);
      if (still || !ms) { shown = n; view.paintTrace(tr, 0, n); readout(); if (then) then(); return; }
      sp = { t0: -1, dur: ms, then: then }; kick();
    }
    function settleAll() {                       // the search jumps to its end
      if (intro) { intro = null; view.setReveal(null); }
      if (shown < n) { view.paintTrace(tr, shown, n); shown = n; }
      sp = null; marks.length = 0;
    }
    function startTour(instant) {
      var stops = places.slice(1), first = true;
      tourOn = true;
      (function next() {
        if (touched) return;
        if (onScreen || first) { var p = stops[tourIdx++ % stops.length]; setDest(p.node, p.name, first && instant === true); }
        first = false; tour = setTimeout(next, 3600);
      })();
    }
    // the opening: roads are inked from the start outwards, main roads first; then the search; then the first route
    function open() {
      var key = new Float32Array(g.m), delay = [0, 0.07, 0.16, 0.28, 0.4], sx = g.x[start], sy = g.y[start], far = 1, e;
      [[0, 0], [view.w, 0], [0, view.h], [view.w, view.h]].forEach(function (c) { far = Math.max(far, Math.hypot((c[0] - view.ox) / view.s - sx, (c[1] - view.oy) / view.s - sy)); });
      for (e = 0; e < g.m; e++) { var m = view.edgeMid(e); key[e] = Math.min(1, delay[Math.min(4, net.ecls[e])] + 0.6 * Math.min(1, Math.hypot(m[0] - sx, m[1] - sy) / far)); }
      intro = { key: key, sorted: Float32Array.from(key).sort(), t0: -1, dur: 1200, count: 0 };
      opening = true;
      view.setReveal(key, 0); view.pinNode('from', start, 'from', startName);
      document.addEventListener('pointerdown', skip, true); document.addEventListener('keydown', skip, true);
      readout(); kick();
    }
    function endOpening() { opening = false; document.removeEventListener('pointerdown', skip, true); document.removeEventListener('keydown', skip, true); }
    function skip() {                            // any click or key ends the opening at its last frame
      if (!opening) return;
      endOpening(); settleAll(); view.pinNode('from', start, 'from', startName);
      if (route) route.dur = 0; else if (!tourOn) startTour(true);
      kick();
    }
    view.el.addEventListener('click', function (ev) {
      skip(); touched = true; clearTimeout(tour);
      var node = view.pick(ev.clientX, ev.clientY), p = nearestPlace(node);
      if (mode === 'to') { settleAll(); setDest(node, p ? p.name : 'Destination'); }
      else { var keep = dest, keepName = destName; start = node; startName = p ? p.name : 'Start'; compute(); spread(2200, function () { if (keep >= 0) setDest(keep, keepName); }); }
    });
    var bTo = $('#hero-mode-to'), bFrom = $('#hero-mode-from');
    bTo.addEventListener('click', function () { mode = 'to'; press(bTo, bFrom); });
    bFrom.addEventListener('click', function () { mode = 'from'; press(bFrom, bTo); });
    var sel = $('#hero-dest');
    sel.innerHTML = '<option value="">Route to…</option>' + places.slice(1).map(function (p) { return '<option value="' + p.node + '">' + p.name + '</option>'; }).join('');
    sel.addEventListener('change', function () {
      if (sel.value === '') return;
      skip(); touched = true; clearTimeout(tour); settleAll();
      var p = places.filter(function (q) { return String(q.node) === sel.value; })[0]; setDest(p.node, p.name);
    });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { onScreen = en[en.length - 1].isIntersecting; }).observe(view.el);
    compute();
    if (still) spread(0, startTour); else open();
  }

  // ------------------------------------------------------------------ the race: one timeline for five searches
  function race() {
    var lanes = $$('#race-grid .lane').map(function (el) {
      return { el: el, algo: el.getAttribute('data-algo'), view: null, tr: null, shown: 0, pts: null, frac: 0, done: false, marks: [], drawn: -1,
        count: $('.count b', el), verdict: $('.verdict', el), time: $('.time', el), place: null, row: null, bar: null, num: null, tick: null };
    });
    var net = NET.astana(), s = 0, t = 0, raf = 0, rnd = SP.rng(20261215), started = false;
    var rate = 800, tail = 480, longest = 1, total = 1, base = 1, pos = 0, playing = false, last = -1, told = false, uiStep = -1;
    var selFrom = $('#race-from'), selTo = $('#race-to'), board = $('#race-board'), scrub = $('#race-scrub'), playBtn = $('#race-play'), stepOut = $('#race-step'), ticks = $('#race-marks');
    var LABEL = { dijkstra: 'Dijkstra', bidirectional: 'Bidirectional', astar: 'A*', alt: 'ALT', ch: 'Hierarchy' }, SHORT = { dijkstra: 'Dijkstra', bidirectional: 'Bidir', astar: 'A*', alt: 'ALT', ch: 'CH' };
    var ORD = ['', '1st', '2nd', '3rd', '4th', '5th'];
    lanes.forEach(function (L) {
      L.place = document.createElement('span'); L.place.className = 'place';
      L.view = new MapView($('.map', L.el), net, { pad: 6 });
      L.view.onRedraw = function () { if (!L.tr) return; L.view.clear(); L.view.paintTrace(L.tr, 0, L.shown); L.pts = null; L.marks.length = 0; drawTop(L, 0); };
      L.view.el.addEventListener('click', function (ev) { t = L.view.pick(ev.clientX, ev.clientY); selTo.value = ''; go(); });
    });
    function fillSelects() {
      var opts = net.places.map(function (p) { return '<option value="' + p.node + '">' + p.name + '</option>'; }).join('');
      selFrom.innerHTML = opts + '<option value="">a random point</option>'; selTo.innerHTML = opts + '<option value="">a random point</option>';
      selFrom.disabled = selTo.disabled = !net.places.length;
      if (net.places.length) { selFrom.value = String(net.places[0].node); selTo.value = String(net.places[4].node); s = net.places[0].node; t = net.places[4].node; }
      else { selFrom.value = selTo.value = ''; pair(); }
    }
    function pair() { do { s = Math.floor(rnd() * net.g.n); t = Math.floor(rnd() * net.g.n); } while (s === t); }
    function label(node, fallback) { var p = net.places.filter(function (q) { return q.node === node; })[0]; return p ? p.name : fallback; }

    // a new query: run all five to completion, then replay them on a common clock (one settled vertex per step)
    function go() {
      board.innerHTML = '';
      lanes.forEach(function (L) {
        var off = L.algo === 'astar' && !net.vmax;
        L.el.classList.toggle('off', off); L.el.classList.remove('done');
        L.shown = 0; L.frac = 0; L.pts = null; L.done = false; L.marks.length = 0; L.drawn = -1;
        L.tr = off ? null : NET.run(net, L.algo, s, t);
        L.view.clear(); if (off) L.view.clearPins();
        L.count.textContent = '0'; L.verdict.innerHTML = off ? 'No coordinates to aim at: same as Dijkstra' : '&nbsp;'; L.time.textContent = ''; L.place.textContent = '';
        if (off) return;
        if (L.algo === 'alt') NET.landmarks(net).nodes.forEach(function (u, i) { L.view.pinNode('lm' + i, u, 'lm'); });
        L.view.pinNode('from', s, 'from', lanes.indexOf(L) === 0 ? label(s, 'Start') : ''); L.view.pinNode('to', t, 'to', lanes.indexOf(L) === 0 ? label(t, 'Target') : '');
        var row = document.createElement('div'); row.className = 'board__row';
        row.innerHTML = '<span>' + LABEL[L.algo] + '</span><span class="board__bar"><i></i><u></u></span><span class="num">0</span>'; board.appendChild(row);
        L.row = row; L.bar = $('i', row); L.tick = $('u', row); L.num = $('.num', row);
      });
      var act = lanes.filter(function (L) { return L.tr; });
      base = lanes[0].tr.settled; longest = Math.max.apply(null, act.map(function (L) { return L.tr.settled; }));
      rate = Math.max(90, base / 5.2); tail = rate * 0.6; total = longest + tail;
      act.forEach(function (L) {
        L.place.textContent = ORD[1 + act.filter(function (M) { return M.tr.settled < L.tr.settled; }).length];
        L.tick.style.left = (100 * L.tr.settled / longest).toFixed(2) + '%';
      });
      scrub.max = String(Math.ceil(total)); scrub.disabled = false; playBtn.disabled = false; layTicks();
      pos = still ? total : 0; playing = !still; last = -1; told = false; uiStep = -1;
      if (still) { apply(0); syncUi(); } else { syncUi(); kick(); }
    }
    // where each search finishes on the timeline; names that would collide share one label
    function layTicks() {
      var act = lanes.filter(function (L) { return L.tr; }).sort(function (a, b) { return a.tr.settled - b.tr.settled; }), prev = null;
      ticks.innerHTML = '';
      act.forEach(function (L) {
        var x = L.tr.settled / total, i = document.createElement('i'), b = document.createElement('b');
        i.style.setProperty('--x', x.toFixed(4)); if (x > 0.86) i.className = 'r'; else if (x < 0.08) i.className = 'l';
        b.textContent = SHORT[L.algo]; i.appendChild(b); ticks.appendChild(i); L.mark = i;
        if (prev && b.getBoundingClientRect().left < prev.getBoundingClientRect().right + 8) { prev.textContent += ', ' + SHORT[L.algo]; i.removeChild(b); } else prev = b;
        i.classList.toggle('on', L.done);
      });
    }
    function drawTop(L, now) {
      var live = false;
      L.view.clear('top');
      if (L.marks.length > 1) { L.view.paintFront(L.tr, L.marks, now, FRONT); live = true; }
      if (L.frac > 0) {
        if (!L.pts) L.pts = L.view.pathPoints(L.tr.path);
        var head = L.view.drawRoute(L.pts, easeInOut(L.frac));
        if (L.frac < 1) L.view.drawHead(head);
      }
      return live;
    }
    // puts every lane in the state of timeline position `pos` (in steps); works in both directions
    function apply(now) {
      var step = Math.floor(pos), live = false, all = true;
      lanes.forEach(function (L) {
        if (!L.tr) return;
        var n = L.tr.settled, to = Math.min(n, step), jump = to < L.shown || to - L.shown > rate * 0.35;
        if (to < L.shown) { L.view.clear('ink'); L.shown = 0; }
        if (to > L.shown) { L.view.paintTrace(L.tr, L.shown, to); L.shown = to; }
        if (jump || still) { L.marks.length = 0; if (!still) L.marks.push([now, L.shown]); }
        else markFront(L.marks, now, L.shown);
        var done = L.shown >= n;
        if (done !== L.done) { L.done = done; if (done) finish(L); else unfinish(L); }
        if (!done) all = false;
        L.frac = done ? clamp01((pos - n) / tail) : 0;
        if (drawTop(L, now)) live = true;
        if (L.drawn !== L.shown) {
          L.drawn = L.shown; L.count.textContent = L.num.textContent = fmtInt(L.shown);
          L.bar.style.transform = 'scaleX(' + Math.max(0.006, L.shown / longest).toFixed(4) + ')';
        }
      });
      if (all && !told) {
        told = true;
        announce('Search finished. Vertices examined: ' + lanes.filter(function (L) { return L.tr; }).map(function (L) { return LABEL[L.algo] + ' ' + fmtInt(L.tr.settled); }).join(', ') + '.');
      }
      return live;
    }
    function finish(L) {
      var ratio = base / L.tr.settled;
      L.verdict.textContent = L.algo === 'dijkstra' ? 'Baseline' : (ratio > 1.08 ? (ratio >= 10 ? Math.round(ratio) : ratio.toFixed(1)) + '× fewer vertices than Dijkstra' : (ratio < 0.93 ? (1 / ratio).toFixed(1) + '× more vertices than Dijkstra' : 'About the same as Dijkstra'));
      L.verdict.insertBefore(L.place, L.verdict.firstChild);               // its place in the finishing order, stamped in front of the verdict
      L.time.textContent = net.roads ? fmtTime(L.tr.d) + ' · ' + NET.pathKm(net, L.tr.path).toFixed(1) + ' km' : 'cost ' + fmtInt(L.tr.d);
      L.el.classList.add('done'); L.row.classList.add('locked'); if (L.mark) L.mark.classList.add('on');
    }
    function unfinish(L) {
      L.verdict.innerHTML = '&nbsp;'; L.time.textContent = '';
      L.el.classList.remove('done'); L.row.classList.remove('locked'); if (L.mark) L.mark.classList.remove('on');
    }
    function syncUi() {
      var step = Math.min(longest, Math.floor(pos));
      scrub.style.setProperty('--p', (pos / total).toFixed(4));
      if (String(Math.round(pos)) !== scrub.value) scrub.value = String(Math.round(pos));
      if (step !== uiStep) {
        uiStep = step;
        var text = 'Step ' + fmtInt(step) + ' of ' + fmtInt(longest);
        stepOut.textContent = text; scrub.setAttribute('aria-valuetext', text);
      }
      var lab = playing ? 'Pause' : (pos >= total ? 'Replay' : 'Play');
      if (playBtn.textContent !== lab) playBtn.textContent = lab;
    }
    function frame(now) {
      raf = 0;
      if (playing) {
        if (last < 0) last = now;
        pos = Math.min(total, pos + Math.min(100, now - last) / 1000 * rate); last = now;
        if (pos >= total) playing = false;
      }
      var live = apply(now);
      syncUi();
      if (playing || live) raf = requestAnimationFrame(frame);
    }
    function kick() { if (!raf) raf = requestAnimationFrame(frame); }
    function seek(to) { playing = false; pos = Math.max(0, Math.min(total, to)); kick(); }
    scrub.addEventListener('input', function () { if (started) seek(+scrub.value); });
    // arrows move one hundredth of the race, with Shift a single vertex; Page keys a tenth
    scrub.addEventListener('keydown', function (ev) {
      var dir = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1, PageUp: 10, PageDown: -10 }[ev.key];
      if (!dir || !started) return;
      ev.preventDefault(); seek((ev.shiftKey ? Math.floor(pos) : pos) + dir * (ev.shiftKey ? 1 : Math.max(1, total / 100)));
    });
    playBtn.addEventListener('click', function () {
      if (!started) return;
      if (playing) playing = false; else { if (pos >= total) pos = 0; playing = true; last = -1; }
      syncUi(); kick();
    });
    function setNet(which) {
      net = which === 'small' ? NET.small() : NET.astana();
      lanes.forEach(function (L) { L.tr = null; L.view.setNet(net); });
      var A = window.SP_DATA.astana, S = window.SP_DATA.smallworld;
      $('#race-foot').innerHTML = which === 'small'
        ? 'A random graph with ' + fmtInt(S.n) + ' vertices and ' + fmtInt(S.m) + ' links: no geometry, every vertex a few hops from every other. Preparing its hierarchy took <strong>' + (S.chMs / 1000).toFixed(1) + ' s</strong> and added <strong>' + Math.round(100 * S.shortcuts / S.m) + '%</strong> extra links; for the ' + fmtInt(A.n) + ' crossings of Astana it took ' + (A.chMs / 1000).toFixed(1) + ' s and ' + Math.round(100 * A.shortcuts / A.m) + '%. In the thesis experiments the preprocessing of a random graph with 262,144 vertices did not finish within the time limit.'
        : 'Travel times assume free-flow speeds by road class. Streets are treated as two-way, as in the thesis, where the preprocessing techniques are implemented for undirected networks.';
      fillSelects(); started = true; go();
    }
    selFrom.addEventListener('change', function () { s = selFrom.value === '' ? Math.floor(rnd() * net.g.n) : +selFrom.value; started = true; go(); });
    selTo.addEventListener('change', function () { t = selTo.value === '' ? Math.floor(rnd() * net.g.n) : +selTo.value; started = true; go(); });
    $('#race-random').addEventListener('click', function () { pair(); selFrom.value = selTo.value = ''; started = true; go(); });
    $('#race-replay').addEventListener('click', function () { started = true; go(); });
    var bA = $('#race-net-astana'), bS = $('#race-net-small');
    bA.addEventListener('click', function () { press(bA, bS); setNet('astana'); });
    bS.addEventListener('click', function () { press(bS, bA); setNet('small'); });
    var rz = 0; window.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(function () { if (started) layTicks(); }, 200); });
    fillSelects();
    // a first frame that is complete at rest, then the animated run when the section scrolls into view
    lanes.forEach(function (L) { L.view.pinNode('from', s, 'from', ''); L.view.pinNode('to', t, 'to', ''); });
    onVisible($('#race-grid'), function () { if (!started) { started = true; go(); } });
  }

  // ------------------------------------------------------------------ how relaxation works: Dijkstra on eight crossings, one step at a time
  // Vertex: [name, x, y, label dx, label dy]. Edge: [from, to, minutes, side of the line the number sits on].
  var RELAX = /* relax-graph:begin */ {
    "V": [["S", 46, 150, 0, -25], ["A", 150, 58, 0, -25], ["B", 168, 238, 0, 36], ["C", 282, 104, 0, -25], ["D", 300, 244, 0, 36], ["E", 410, 52, 0, -25], ["F", 428, 200, 0, 36], ["T", 520, 124, 0, -25]],
    "E": [[0, 1, 4, 1], [0, 2, 2, -1], [1, 2, 1, 1], [1, 3, 5, 1], [2, 3, 7, 1], [2, 4, 9, -1], [3, 4, 2, 1], [3, 5, 3, 1], [3, 6, 6, 1], [4, 6, 3, -1], [5, 6, 6, 1], [5, 7, 5, 1], [6, 7, 2, -1]]
  } /* relax-graph:end */;
  function relax() {
    var host = $('#relax-graph');
    if (!host || !SP.relaxTrace) return;
    var V = RELAX.V, E = RELAX.E, n = V.length, name = function (i) { return V[i][0]; }, col = function (a, k) { return a.map(function (r) { return r[k]; }); };
    var g = SP.makeGraph(n, Uint32Array.from(col(E, 0)), Uint32Array.from(col(E, 1)), Uint32Array.from(col(E, 2)), Float32Array.from(col(V, 1)), Float32Array.from(col(V, 2)));
    var res = SP.relaxTrace(g, 0), ref = SP.dijkstra(g, 0).dist, target = n - 1, i;
    for (i = 0; i < n; i++) if (res.dist[i] !== ref[i]) throw new Error('explainer: labels disagree with Dijkstra');

    // one snapshot of the whole state per step, so stepping back is as cheap as stepping on
    var states = [], dist = V.map(function () { return Infinity; }), par = V.map(function () { return -1; }), st = V.map(function () { return ''; }), queue = [0], cur = -1;
    function snap(more) { var o = { dist: dist.slice(), par: par.slice(), st: st.slice(), queue: queue.slice(), cur: cur, scan: null, path: null }; for (var k in more) o[k] = more[k]; states.push(o); }
    function num(d) { return d === Infinity ? '∞' : String(d); }
    dist[0] = 0; st[0] = 'q';
    snap({ rule: 'd(S) = 0', say: 'The start S gets the label 0 and enters the queue. All other labels are ∞: no way to them is known yet.' });
    res.events.forEach(function (ev) {
      if (ev[0] === 'settle') {
        var v = ev[1];
        if (cur >= 0) st[cur] = 'fin';
        cur = v; st[v] = 'cur'; queue = queue.filter(function (x) { return x !== v; });
        snap({ rule: 'd(' + name(v) + ') = ' + dist[v] + ' is final', say: v === 0 ? 'The queue hands out its smallest label: S at 0. S now looks along each of its roads.'
          : 'The queue hands out its smallest label: ' + name(v) + ' at ' + dist[v] + ' min. Everything still waiting is at least that far away, so no detour can beat it. The label of ' + name(v) + ' is final.' });
        return;
      }
      var a = ev[1], b = ev[2], old = ev[3] === SP.INF ? Infinity : ev[3], cand = ev[4], w = ev[5], sum = dist[a] + ' + ' + w, text;
      if (cand < old) {
        text = old === Infinity ? 'First way to ' + name(b) + ': ' + sum + ' = ' + cand + ' min through ' + name(a) + '. ' + name(b) + ' enters the queue.'
          : 'Through ' + name(a) + ' it takes ' + sum + ' = ' + cand + ' min, less than the ' + old + ' known so far. The label of ' + name(b) + ' drops and ' + name(b) + ' moves forward in the queue.';
        dist[b] = cand; par[b] = a; st[b] = 'q'; if (queue.indexOf(b) < 0) queue.push(b);
        queue.sort(function (p, q) { return dist[p] - dist[q]; });
      } else text = 'Through ' + name(a) + ' it would take ' + sum + ' = ' + cand + ' min, not less than the ' + old + ' already known. Nothing changes.';
      snap({ scan: [a, b], rule: 'd(' + name(b) + ') = min(' + num(old) + ', ' + sum + ') = ' + Math.min(old, cand), say: text });
    });
    if (cur >= 0) st[cur] = 'fin';
    cur = -1;
    var route = pathTo(par, 0, target);
    snap({ path: route, rule: 'd(' + name(target) + ') = ' + dist[target], say: 'The queue is empty. Each label is the shortest travel time from S. The thick links remember where each label came from; followed back from ' + name(target) + ' they give the route ' + route.map(name).join(' → ') + '.' });

    // the drawing
    var s = svg('svg', { viewBox: '0 0 566 300', role: 'img', 'aria-label': 'A road network of eight crossings, S, A to F and T, with the travel time in minutes written on every road' }, host);
    var eEl = E.map(function (e) { var a = V[e[0]], b = V[e[1]]; return svg('line', { x1: a[1], y1: a[2], x2: b[1], y2: b[2], 'class': 'e' }, s); });
    E.forEach(function (e) {
      var a = V[e[0]], b = V[e[1]], dx = b[1] - a[1], dy = b[2] - a[2], l = Math.hypot(dx, dy), side = e[3] || 1;
      svg('text', { x: ((a[1] + b[1]) / 2 + side * dy / l * 13).toFixed(1), y: ((a[2] + b[2]) / 2 - side * dx / l * 13 + 4.5).toFixed(1), 'class': 'w' }, s).textContent = e[2];
    });
    var dot = svg('circle', { r: 5.5, 'class': 'pulse' }, s);
    var vEl = V.map(function (v) { var gEl = svg('g', { 'class': 'v' }, s); svg('circle', { cx: v[1], cy: v[2], r: 16 }, gEl); svg('text', { x: v[1], y: v[2] + 5.5, 'class': 'nm' }, gEl).textContent = v[0]; return gEl; });
    var dEl = V.map(function (v, k) { var el = svg('text', { x: v[1] + v[3], y: v[2] + v[4], 'class': 'd inf' }, vEl[k]); el.textContent = '∞'; return el; });
    var chips = V.map(function (v) { var c = document.createElement('span'); c.className = 'chip'; c.innerHTML = '<b></b><i></i>'; c.firstChild.textContent = v[0]; return c; });
    var rows = { q: $('#relax-queue'), cur: $('#relax-cur'), fin: $('#relax-done') }, sayEl = $('#relax-say'), ruleEl = $('#relax-rule'), countEl = $('#relax-count');
    var bBack = $('#relax-back'), bStep = $('#relax-step'), bPlay = $('#relax-play'), bReset = $('#relax-reset'), idx = 0, timer = 0, ticker = 0, playing = false;

    function paint(S, anim) {
      var onPath = {}, k;
      if (S.path) for (k = 0; k + 1 < S.path.length; k++) { onPath[S.path[k] + '-' + S.path[k + 1]] = 1; onPath[S.path[k + 1] + '-' + S.path[k]] = 1; }
      E.forEach(function (e, j) {
        var a = e[0], b = e[1], cls = 'e';
        if (S.par[a] === b || S.par[b] === a) cls += ' tree';
        if (S.scan && ((S.scan[0] === a && S.scan[1] === b) || (S.scan[0] === b && S.scan[1] === a))) cls += ' scan';
        if (onPath[a + '-' + b]) cls += ' path';
        eEl[j].setAttribute('class', cls);
      });
      V.forEach(function (v, j) {
        vEl[j].setAttribute('class', 'v' + (S.st[j] ? ' ' + S.st[j] : '') + (S.scan && S.scan[1] === j ? ' tgt' : ''));
        var text = num(S.dist[j]);
        if (dEl[j].textContent !== text) { dEl[j].textContent = text; dEl[j].setAttribute('class', S.dist[j] === Infinity ? 'd inf' : 'd'); if (anim) dEl[j].animate([{ transform: 'scale(1.55)' }, { transform: 'none' }], { duration: 260, easing: SETTLE }); }
      });
      // the chips move between the three rows; FLIP: measure, re-order, then animate from the old place
      var before = chips.map(function (c) { return anim && c.parentNode ? c.getBoundingClientRect() : null; });
      var fin = []; for (k = 0; k < n; k++) if (S.st[k] === 'fin') fin.push(k);
      fin.sort(function (p, q) { return S.dist[p] - S.dist[q]; });
      chips.forEach(function (c) { if (c.parentNode) c.parentNode.removeChild(c); });
      [['q', S.queue], ['cur', S.cur >= 0 ? [S.cur] : []], ['fin', fin]].forEach(function (r) {
        r[1].forEach(function (j) { chips[j].className = 'chip chip--' + r[0]; chips[j].lastChild.textContent = num(S.dist[j]); rows[r[0]].appendChild(chips[j]); });
      });
      if (!anim) return;
      chips.forEach(function (c, j) {
        if (!c.parentNode) return;
        var b = c.getBoundingClientRect(), a = before[j];
        if (!a) c.animate([{ transform: 'scale(.6)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 220, easing: SETTLE });
        else if (Math.abs(a.left - b.left) > 0.5 || Math.abs(a.top - b.top) > 0.5) c.animate([{ transform: 'translate(' + (a.left - b.left) + 'px,' + (a.top - b.top) + 'px)' }, { transform: 'none' }], { duration: 300, easing: EASE });
      });
    }
    // forward steps show the cause first (the road being tried, a dot running along it), then the effect
    function show(k, forward) {
      clearTimeout(timer);
      idx = Math.max(0, Math.min(states.length - 1, k));
      var S = states[idx], anim = canTween;
      ruleEl.textContent = S.rule; sayEl.textContent = S.say; countEl.textContent = 'Step ' + idx + ' of ' + (states.length - 1);
      bBack.disabled = idx === 0; bStep.disabled = idx === states.length - 1;
      if (anim && forward && S.scan) {
        var before = states[idx - 1], a = V[S.scan[0]], b = V[S.scan[1]];
        paint({ dist: before.dist, par: before.par, st: before.st, queue: before.queue, cur: before.cur, scan: S.scan, path: null }, false);
        dot.animate([{ transform: 'translate(' + a[1] + 'px,' + a[2] + 'px)', opacity: 1 }, { transform: 'translate(' + b[1] + 'px,' + b[2] + 'px)', opacity: 1 }], { duration: 320, easing: 'cubic-bezier(.4, 0, .2, 1)' });
        timer = setTimeout(function () { paint(S, true); }, 320);
      } else paint(S, anim);
    }
    function play(on) {
      playing = on; clearInterval(ticker); bPlay.textContent = on ? 'Pause' : 'Play';
      if (!on) return;
      if (idx >= states.length - 1) show(0, false); else show(idx + 1, true);
      ticker = setInterval(function () { if (idx >= states.length - 1) { play(false); return; } show(idx + 1, true); }, 1500);
    }
    bStep.addEventListener('click', function () { play(false); show(idx + 1, true); });
    bBack.addEventListener('click', function () { play(false); show(idx - 1, false); });
    bReset.addEventListener('click', function () { play(false); show(0, false); });
    bPlay.addEventListener('click', function () { play(!playing); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { if (!en[en.length - 1].isIntersecting && playing) play(false); }).observe(host);
    paint(states[0], false); show(0, false);
  }

  // ------------------------------------------------------------------ frontier (queue size)
  function frontier() {
    var sides = [{ id: 'a', net: NET.astana(), src: NET.astana().places[1].node }, { id: 'b', net: NET.small(), src: 0 }], raf = 0;
    sides.forEach(function (S) {
      S.view = new MapView($('#front-' + S.id), S.net, { pad: 6 });
      S.res = SP.dijkstra(S.net.g, S.src); S.tr = { order: S.res.order, par: new Int32Array(S.res.order.length), dk: new Uint32Array(S.res.order.length), side: null, chords: false };
      var mx = 1; for (var i = 0; i < S.res.order.length; i++) { S.tr.par[i] = S.res.parent[S.res.order[i]]; S.tr.dk[i] = S.res.dist[S.res.order[i]]; if (S.tr.dk[i] > mx) mx = S.tr.dk[i]; }
      S.tr.band = S.net.band || Math.ceil(mx / 5.5); S.shown = 0; S.peak = 0;
      S.spark = $('#front-' + S.id + '-spark'); S.view.onRedraw = function () { S.view.clear(); S.view.paintTrace(S.tr, 0, S.shown); dots(S); };
      S.view.pinNode('from', S.src, 'from', '');
    });
    function dots(S) {
      var g = S.net.g, ctx = S.view.top, step = S.shown, touch = S.res.touch, settleAt = S.res.settleAt, r = S.view.lineW(S.net.roads ? 2.2 : 2.6);
      S.view.clear('top'); if (step >= S.res.order.length) return;
      ctx.fillStyle = T.counter; ctx.beginPath();
      for (var u = 0; u < g.n; u++) if (touch[u] >= 0 && touch[u] <= step && settleAt[u] >= step) { var x = S.view.X(g.x[u]), y = S.view.Y(g.y[u]); ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, 6.2832); }
      ctx.fill();
    }
    function spark(S) {
      var c = S.spark, w = c.clientWidth, h = c.clientHeight, dpr = Math.min(window.devicePixelRatio || 1, 2), ctx = c.getContext('2d'), n = S.res.order.length, q = S.res.qsize, top = 0.7;
      if (c.width !== Math.round(w * dpr)) { c.width = Math.round(w * dpr); c.height = Math.round(h * dpr); }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
      ctx.strokeStyle = T.rule; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, h - 0.5); ctx.lineTo(w, h - 0.5); ctx.moveTo(0, 6); ctx.lineTo(w, 6); ctx.stroke();
      ctx.fillStyle = T.ink2; ctx.font = '10.5px ' + getComputedStyle(document.body).getPropertyValue('--mono'); ctx.fillText('queue size over the run; top line = 70% of all vertices', 8, 17);
      if (!S.shown) return;
      ctx.beginPath(); ctx.moveTo(0, h);
      var stepPx = Math.max(1, Math.floor(S.shown / w));
      for (var i = 0; i < S.shown; i += stepPx) ctx.lineTo(i / n * w, h - (q[i] / S.net.g.n) / top * (h - 6));
      ctx.lineTo(S.shown / n * w, h); ctx.closePath(); ctx.fillStyle = T.amber[1]; ctx.fill();
      ctx.beginPath(); for (i = 0; i < S.shown; i += stepPx) ctx[i ? 'lineTo' : 'moveTo'](i / n * w, h - (q[i] / S.net.g.n) / top * (h - 6));
      ctx.strokeStyle = T.counter; ctx.lineWidth = 2; ctx.stroke();
    }
    function show(S, to) {
      if (to > S.shown) { S.view.paintTrace(S.tr, S.shown, to); for (var i = S.shown; i < to; i++) if (S.res.qsize[i] > S.peak) S.peak = S.res.qsize[i]; S.shown = to; }
      dots(S); spark(S);
      var n = S.net.g.n, now = S.shown < S.res.order.length ? S.res.qsize[Math.max(0, S.shown - 1)] : 0;
      $('#front-' + S.id + '-now').textContent = (100 * now / n).toFixed(1) + '%'; $('#front-' + S.id + '-peak').textContent = (100 * S.peak / n).toFixed(1) + '%';
    }
    function play() {
      cancelAnimationFrame(raf);
      sides.forEach(function (S) { S.shown = 0; S.peak = 0; S.view.clear(); });
      if (still) { sides.forEach(function (S) { show(S, S.res.order.length); }); return; }
      var t0 = performance.now(), dur = 9000;
      (function frame(now) {
        var p = Math.min(1, (now - t0) / dur);
        sides.forEach(function (S) { show(S, Math.floor(p * S.res.order.length)); });
        if (p < 1) raf = requestAnimationFrame(frame);
      })(t0);
    }
    $('#front-play').addEventListener('click', play);
    sides.forEach(function (S) { spark(S); });
    onVisible($('#front-a'), play);
  }

  // ------------------------------------------------------------------ charts are drawn once, when they are first seen
  // Without an observer, with reduced motion or in print the chart simply stands in its final state.
  function drawOnView(host, run) {
    if (!canTween || !('IntersectionObserver' in window)) return;
    var done = false, io;
    function reveal(animated) { if (done) return; done = true; io.disconnect(); host.classList.remove('will-draw'); if (animated) run(); }
    host.classList.add('will-draw');
    io = new IntersectionObserver(function (en) { if (en[en.length - 1].isIntersecting) reveal(true); }, { threshold: 0.3 });
    io.observe(host); window.addEventListener('beforeprint', function () { reveal(false); });
  }
  function pop(el, delay) { el.animate([{ opacity: 0, transform: 'scale(.3)' }, { opacity: 1, transform: 'none' }], { duration: 220, delay: delay, easing: EASE, fill: 'backwards' }); }
  function grow(el, delay, ms) { el.animate([{ transform: 'scaleX(0)' }, { transform: 'none' }], { duration: ms, delay: delay, easing: EASE, fill: 'backwards' }); }
  function fade(el, delay) { el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, delay: delay, easing: 'ease-out', fill: 'backwards' }); }

  // ------------------------------------------------------------------ measured single-source times (bars with tabs)
  function ssspBars() {
    if (!R) return;
    var nets = [['FLA-d', 'Roads, Florida'], ['GRID-1000x1000', 'Grid'], ['GNM-1M', 'Random'], ['BA-1M', 'Scale-free'], ['RGG-1M', 'Geometric'], ['SKITTER', 'Internet']].filter(function (x) { return R.sssp[x[0]]; });
    var algos = [['dijkstra_binary', 'Binary heap'], ['dijkstra_lazy', 'Lazy binary heap'], ['dijkstra_8ary', '8-ary heap'], ['dijkstra_pairing', 'Pairing heap'], ['dijkstra_radix', 'Radix heap'],
      ['dial', 'Dial buckets'], ['spfa_slf', 'SPFA + SLF'], ['bellman_ford', 'Bellman-Ford']];
    var tabs = $('#sssp-tabs'), box = $('#sssp-bars'), MAX = 3.2;
    box.innerHTML = algos.map(function (a, i) { return '<div class="bars__row" style="--i:' + i + '"><span>' + a[1] + '</span><span class="bars__track"><i></i></span><span class="num"></span></div>'; }).join('');
    var rows = $$('.bars__row', box);
    function show(key) {
      var d = R.sssp[key], base = d.dijkstra_binary.ms, vals = algos.map(function (a) { return d[a[0]].ms / base; }), best = Math.min.apply(null, vals);
      rows.forEach(function (row, i) {
        var v = vals[i];
        row.classList.toggle('best', v === best); row.classList.toggle('ref', i === 0 && v !== best);
        $('i', row).style.transform = 'scaleX(' + Math.min(1, v / MAX).toFixed(4) + ')';
        $('.num', row).textContent = (v >= 10 ? Math.round(v) : v.toFixed(2)) + '×' + (v > MAX ? ' ▸' : '');
        row.title = algos[i][1] + ': ' + d[algos[i][0]].ms.toFixed(1) + ' ms';
      });
      $('#sssp-cap').textContent = NAMES[key] + ', ' + fmtInt(R.graphs[key].n) + ' vertices: binary heap ' + base.toFixed(0) + ' ms. Bars longer than ' + MAX + '× are cut off. Median of 10 sources. Thesis, Table 3.1.';
    }
    nets.forEach(function (nw, i) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = nw[1]; b.setAttribute('aria-pressed', i === 0 ? 'true' : 'false');
      b.addEventListener('click', function () { $$('button', tabs).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); b.setAttribute('aria-pressed', 'true'); show(nw[0]); });
      tabs.appendChild(b);
    });
    show(nets[0][0]);
    drawOnView(box, function () {});                 // the bars have a CSS transition: lifting .will-draw is enough
  }

  // ------------------------------------------------------------------ link failures
  function failures() {
    var net = NET.astana(), g = net.g, view = new MapView($('#fail-map'), net, { pad: 4, cover: true }), root = net.places[0].node;
    var dyn = new SP.DynamicSPT(g, root), closed = [], fresh = [], busy = false, events = 0, repairedTotal = 0, rnd = SP.rng(77);
    var steps = $$('#fail-steps li'), out = $('#fail-readout'), run = null, raf = 0, stepKey = '';
    function band(d) { return Math.min(5, Math.floor(d / net.band)); }
    function tree() {
      view.clear('ink'); var w = view.lineW(2.1);
      for (var u = 0; u < g.n; u++) if (dyn.parent[u] >= 0) view.paintLink(view.ink, dyn.parent[u], u, T.tint[band(dyn.dist[u])], w);
    }
    function dashes() {
      var ctx = view.top;
      ctx.setLineDash([3, 4]); closed.forEach(function (e) { ctx.strokeStyle = T.ink; ctx.lineWidth = view.lineW(2.4); ctx.beginPath(); view.trace(ctx, e); ctx.stroke(); }); ctx.setLineDash([]);
    }
    function overlay() {
      var ctx = view.top; view.clear('top');
      fresh.forEach(function (l) { view.paintLink(ctx, l[0], l[1], T.amber[1], view.lineW(7)); });
      fresh.forEach(function (l) { view.paintLink(ctx, l[0], l[1], T.tint[5], view.lineW(2.6)); });
      dashes();
    }
    // one frame of a running repair: the discarded subtree in amber with its moving edge, then the restored links in blue
    function drawRun(now) {
      var w = view.lineW(2.6);
      view.clear('top');
      view.paintLinks(view.top, run.old, run.sub, 0, run.a, T.amber[1], w);
      if (run.marks.length > 1) view.paintFront(run.tr, run.marks, now, FRONT);
      if (run.b) view.paintLinks(view.top, dyn.parent, run.rep, 0, run.b, T.tint[5], w);
      dashes();
    }
    view.onRedraw = function () { tree(); if (run) { run.marks.length = 0; drawRun(0); } else overlay(); };
    view.pinNode('root', root, 'from', 'Root');
    function subtreeSizes() { var size = new Uint32Array(g.n).fill(1), order = SP.dijkstra(g, root).order; for (var i = order.length - 1; i > 0; i--) { var v = order[i]; if (dyn.parent[v] >= 0) size[dyn.parent[v]] += size[v]; } return size; }
    // `active` is the step being carried out, the first `done` steps are ticked off
    function setSteps(active, done) {
      var key = active + '/' + done; if (key === stepKey) return; stepKey = key;
      steps.forEach(function (li, i) { li.classList.toggle('on', i === active); li.classList.toggle('done', i < done); });
    }
    function frame(now) {
      raf = 0;
      if (!run) return;
      if (run.t0 < 0) run.t0 = now;
      var el = now - run.t0, t2 = el - run.d1 - 260, ns = run.sub.length, nr = run.rep.length;
      run.a = Math.min(ns, Math.ceil(ns * easeOut(clamp01(el / run.d1))));
      run.b = t2 > 0 ? Math.min(nr, Math.ceil(nr * clamp01(t2 / run.d2))) : 0;
      markFront(run.marks, now, run.a);
      var phase = el < run.d1 ? 0 : (t2 < run.d2 * 0.25 ? 1 : 2), finished = t2 >= run.d2;
      setSteps(finished ? -1 : phase, finished ? 3 : phase);
      out.innerHTML = '<strong>Tree link closed.</strong> ' + (phase === 0 ? 'Labels discarded: ' + fmtInt(run.a) + '.'
        : (phase === 1 ? 'Labels discarded: ' + fmtInt(ns) + '. Re-attaching them through neighbours outside the subtree.' : 'Dijkstra inside the subtree: ' + fmtInt(run.b) + ' of ' + fmtInt(nr) + ' labels restored.'));
      drawRun(now);
      if (!finished) { raf = requestAnimationFrame(frame); return; }
      out.innerHTML = run.summary; announce(plain(run.summary));
      setTimeout(function () {
        run.rep.forEach(function (u) { if (dyn.parent[u] >= 0) fresh.push([dyn.parent[u], u]); });
        run = null; tree(); overlay(); busy = false;
      }, 450);
    }
    function close(e) {
      if (busy || e < 0 || closed.indexOf(e) >= 0) return;
      var old = dyn.parent.slice(), wasTree = dyn.isTreeEdge(e), res = dyn.setWeight(e, SP.DOWN), mid = view.edgeMid(e);
      closed.push(e); view.pin('x' + e, mid[0], mid[1], 'x'); events++;
      var cut = 0; res.subtree.forEach(function (u) { if (dyn.dist[u] === SP.INF) cut++; });
      repairedTotal += res.subtree.length;
      $('#fail-share').textContent = (100 * repairedTotal / (events * g.n)).toFixed(2) + '%';
      $('#fail-share-cap').textContent = 'of the network had to be recomputed per closure, averaged over your ' + events + (events === 1 ? ' closure' : ' closures') + '. A full recomputation is 100%.';
      var summary = !wasTree ? '<strong>This street is not in the tree.</strong> Nothing to repair: the update costs constant time.'
        : '<strong>Tree link closed.</strong> Repaired ' + fmtInt(res.subtree.length) + ' of ' + fmtInt(g.n) + ' crossings (' + (100 * res.subtree.length / g.n).toFixed(2) + '%)' + (cut ? ', ' + fmtInt(cut) + ' of them now cut off' : '') + '. A recomputation would settle all ' + fmtInt(g.n) + '.';
      fresh = [];
      if (!wasTree || still) {
        res.repaired.forEach(function (u) { if (dyn.parent[u] >= 0) fresh.push([dyn.parent[u], u]); });
        tree(); overlay(); setSteps(-1, wasTree ? 3 : 0); out.innerHTML = summary; announce(plain(summary)); return;
      }
      busy = true;
      var sub = res.subtree, rep = res.repaired;
      run = { old: old, sub: sub, rep: rep, tr: { order: sub, par: sub.map(function (u) { return old[u]; }), chords: false }, a: 0, b: 0, t0: -1, marks: [], summary: summary,
        d1: Math.min(1100, 320 + sub.length * 3), d2: Math.min(1100, 300 + rep.length * 4) };
      setSteps(0, 0);
      if (!raf) raf = requestAnimationFrame(frame);
    }
    view.el.addEventListener('click', function (ev) { close(view.pickEdge(ev.clientX, ev.clientY)); });
    $('#fail-random').addEventListener('click', function () {
      var size = subtreeSizes(), pool = [];
      for (var u = 0; u < g.n; u++) if (dyn.parent[u] >= 0 && size[u] >= 25 && size[u] <= 1200) pool.push(u);
      if (!pool.length) for (u = 0; u < g.n; u++) if (dyn.parent[u] >= 0) pool.push(u);
      var pick = pool[Math.floor(rnd() * pool.length)]; close(NET.edgeBetween(net, dyn.parent[pick], pick));
    });
    $('#fail-reset').addEventListener('click', function () {
      if (busy) return;
      closed.forEach(function (e) { dyn.setWeight(e, g.ew[e]); view.unpin('x' + e); });
      closed = []; fresh = []; tree(); overlay(); setSteps(-1, 0);
      out.textContent = 'All streets reopened. Every street is tinted by its driving time from the root.'; announce(out.textContent);
    });
    tree();
  }

  // ------------------------------------------------------------------ charts
  function logScale(lo, hi, a, b) { var l0 = Math.log10(lo), l1 = Math.log10(hi); return function (v) { return a + (Math.log10(v) - l0) / (l1 - l0) * (b - a); }; }
  function chartP2P() {
    if (!R) return;
    var order = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'NY-t', 'BAY-t', 'COL-t', 'FLA-t', 'GRID-512x512', 'RGG-256k', 'BA-16k', 'GNM-16k', 'BA-256k', 'GNM-256k', 'CAIDA-AS', 'SKITTER'].filter(function (g) { return R.p2p[g]; });
    var W = 640, rowH = 23, L = 128, Rr = 20, top = 34, H = top + order.length * rowH + 26, x = logScale(0.7, 20000, L, W - Rr), host = $('#chart-p2p'), drawn = [];
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Speed-up of bidirectional search, ALT and contraction hierarchies over Dijkstra on fourteen networks' }, host);
    [1, 10, 100, 1000, 10000].forEach(function (v) {
      svg('line', { x1: x(v), x2: x(v), y1: top - 6, y2: H - 22, stroke: v === 1 ? T.ink : T.rule, 'stroke-width': v === 1 ? 1.5 : 1 }, s);
      svg('text', { x: x(v), y: H - 8, 'text-anchor': 'middle' }, s).textContent = fmtInt(v) + '×';
    });
    var series = [['bidirectional', 'Bidirectional', T.ink, 'circle'], ['alt', 'ALT-16', T.tint[3], 'rect'], ['ch', 'Contraction hierarchy', T.route, 'diamond']];
    var lx = L; series.forEach(function (se) { mark(s, se[3], lx + 6, 14, se[2]); var tx = svg('text', { x: lx + 17, y: 18, 'class': 'lab' }, s); tx.textContent = se[1]; lx += 30 + se[1].length * 7.2; });
    order.forEach(function (gname, i) {
      var y = top + i * rowH + rowH / 2, a = R.p2p[gname].algos, row = { marks: [] };
      if (i === 8 || i === 10) svg('line', { x1: 0, x2: W, y1: top + i * rowH, y2: top + i * rowH, stroke: T.rule, 'stroke-dasharray': '2 3' }, s);
      svg('text', { x: L - 12, y: y + 4, 'text-anchor': 'end', 'class': 'lab' }, s).textContent = NAMES[gname] || gname;
      var xs = series.filter(function (se) { return a[se[0]]; }).map(function (se) { return x(Math.max(0.75, a[se[0]].speedup)); });
      row.line = svg('line', { x1: Math.min.apply(null, xs), x2: Math.max.apply(null, xs), y1: y, y2: y, stroke: T.rule, 'stroke-width': 2, 'class': 'grow' }, s);
      series.forEach(function (se) {
        if (!a[se[0]]) return;
        var m = mark(s, se[3], x(Math.max(0.75, a[se[0]].speedup)), y, se[2], 'mk');
        tip(m, (NAMES[gname] || gname) + ' · ' + se[1] + ': ' + sig(a[se[0]].speedup) + '× (' + fmtInt(a[se[0]].settled) + ' vertices scanned)');
        row.marks.push(m);
      });
      drawn.push(row);
    });
    drawOnView(host, function () {
      drawn.forEach(function (row, i) { grow(row.line, i * 32, 380); row.marks.forEach(function (m, j) { pop(m, i * 32 + 150 + j * 40); }); });
    });
  }
  function mark(s, shape, x, y, color, cls) {
    var common = { fill: color, stroke: T.sheet, 'stroke-width': 1.5 };
    if (cls) common['class'] = cls;
    if (shape === 'circle') return svg('circle', Object.assign({ cx: x, cy: y, r: 5.5 }, common), s);
    if (shape === 'rect') return svg('rect', Object.assign({ x: x - 5, y: y - 5, width: 10, height: 10 }, common), s);
    return svg('path', Object.assign({ d: 'M' + x + ' ' + (y - 7) + 'l7 7l-7 7l-7 -7z' }, common), s);
  }
  function chartScale() {
    if (!R) return;
    var fam = R.scale.gnm, series = [['dijkstra_binary', 'Binary heap', T.ink], ['dijkstra_radix', 'Radix heap', '#0a6648'], ['dial', 'Dial buckets', T.tint[3]], ['spfa_slf', 'SPFA + SLF', T.counter]];
    var W = 640, H = 300, L = 46, Rr = 118, top = 16, bot = 34, ns = Object.keys(fam.dijkstra_binary).map(Number).sort(function (a, b) { return a - b; });
    var x = logScale(ns[0], ns[ns.length - 1], L, W - Rr), y = logScale(6, 200, H - bot, top), host = $('#chart-scale'), drawn = [];
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Running time per arc against the number of vertices for four algorithms' }, host);
    [10, 20, 50, 100, 200].forEach(function (v) { svg('line', { x1: L, x2: W - Rr, y1: y(v), y2: y(v), stroke: T.rule }, s); svg('text', { x: L - 8, y: y(v) + 4, 'text-anchor': 'end' }, s).textContent = v; });
    svg('text', { x: L + 8, y: top + 12, 'class': 'halo' }, s).textContent = 'nanoseconds per arc';
    ns.forEach(function (n) { svg('text', { x: x(n), y: H - 12, 'text-anchor': 'middle' }, s).textContent = n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : Math.round(n / 1000) + 'k'; });
    var ends = [];
    series.forEach(function (se) {
      var d = fam[se[0]], pts = ns.filter(function (n) { return d[n]; }).map(function (n) { return [x(n), y(d[n].ns_per_arc), n, d[n].ns_per_arc]; }), one = { dots: [], at: [0] }, acc = 0;
      one.line = svg('path', { d: pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(''), fill: 'none', stroke: se[2], 'stroke-width': 2.4, 'stroke-linejoin': 'round', 'class': 'ln' }, s);
      pts.forEach(function (p, i) {
        if (i) { acc += Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]); one.at.push(acc); }
        var c = svg('circle', { cx: p[0], cy: p[1], r: 4, fill: se[2], stroke: T.sheet, 'stroke-width': 1.5, 'class': 'mk' }, s); tip(c, se[1] + ', n = ' + fmtInt(p[2]) + ': ' + p[3].toFixed(1) + ' ns per arc'); one.dots.push(c);
      });
      one.len = acc; drawn.push(one);
      ends.push({ y: pts[pts.length - 1][1], label: se[1], color: se[2] });
    });
    ends.sort(function (a, b) { return a.y - b.y; });
    for (var i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;       // keep end labels apart
    ends.forEach(function (e) { var t = svg('text', { x: W - Rr + 10, y: e.y + 4, 'class': 'lab' }, s); t.textContent = e.label; t.setAttribute('fill', T.ink); svg('rect', { x: W - Rr + 2, y: e.y - 4, width: 5, height: 8, fill: e.color }, s); });
    // each line is drawn from left to right at constant speed; a point appears when the line reaches it
    drawOnView(host, function () {
      drawn.forEach(function (one, k) {
        var len = Math.ceil(one.len) + 2, dash = len + ' ' + len, t0 = k * 140, ms = 900;
        one.line.animate([{ strokeDasharray: dash, strokeDashoffset: len, opacity: 1 }, { strokeDasharray: dash, strokeDashoffset: 0, opacity: 1 }], { duration: ms, delay: t0, easing: 'linear', fill: 'backwards' });
        one.dots.forEach(function (c, j) { pop(c, t0 + ms * (one.len ? one.at[j] / one.len : 0) - (j ? 40 : 0)); });
      });
    });
  }
  function chartDyn() {
    if (!R) return;
    var DL = R.dynamic_large || {}, SB = R.subtree || {}, order = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'GRID-1000x1000', 'RGG-1M', 'GNM-1M', 'BA-1M', 'SKITTER'].filter(function (g) { return DL[g]; });
    var W = 640, rowH = 27, L = 128, Rr = 214, top = 8, H = top + order.length * rowH + 28, x = logScale(1, 200000, L, W - Rr), host = $('#chart-dyn'), drawn = [];
    if (!order.length) { var none = document.createElement('p'); none.className = 'cap'; none.textContent = 'The measurements for this chart are not in data/results.js yet.'; host.appendChild(none); return; }
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Mean speed-up of the incremental repair over recomputation on eight networks' }, host);
    [1, 10, 100, 1000, 10000, 100000].forEach(function (v) { svg('line', { x1: x(v), x2: x(v), y1: top, y2: H - 24, stroke: v === 1 ? T.ink : T.rule, 'stroke-width': v === 1 ? 1.5 : 1 }, s); svg('text', { x: x(v), y: H - 8, 'text-anchor': 'middle' }, s).textContent = (v >= 10000 ? v / 1000 + 'k' : fmtInt(v)) + '×'; });
    order.forEach(function (gname, i) {
      var d = DL[gname], y = top + i * rowH + 5, ci = d.speedup_ci || [d.speedup, d.speedup];
      svg('text', { x: L - 12, y: y + 12, 'text-anchor': 'end', 'class': 'lab' }, s).textContent = NAMES[gname] || gname;
      var bar = svg('rect', { x: x(1), y: y, width: Math.max(2, x(d.speedup) - x(1)), height: 15, fill: i >= 6 ? T.route : T.tint[4], 'class': 'grow' }, s);
      // 95% bootstrap interval of the speed-up
      var whisker = svg('line', { x1: x(ci[0]), x2: x(ci[1]), y1: y + 7.5, y2: y + 7.5, stroke: T.ink, 'stroke-width': 2, 'class': 'ci' }, s);
      tip(bar, (NAMES[gname] || gname) + ': mean repair ' + d.fail_mean_us.toFixed(1) + ' µs, recomputation ' + (d.full_median_us / 1000).toFixed(0) + ' ms, interval ' + sig(ci[0]) + '–' + sig(ci[1]) + '×');
      svg('text', { x: x(ci[1]) + 8, y: y + 12, 'class': 'halo' }, s).textContent = sig(d.speedup) + '× · ' + (SB[gname] ? fmtInt(SB[gname].mean_subtree) : '?') + ' labels expected';
      drawn.push([bar, whisker]);
    });
    drawOnView(host, function () { drawn.forEach(function (d, i) { grow(d[0], i * 45, 520); fade(d[1], i * 45 + 480); }); });
  }
  function netTable() {
    if (!R) return;
    var body = $('#net-table tbody');
    ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'GRID-1000x1000', 'GNM-1M', 'BA-1M', 'RGG-1M', 'SKITTER', 'CAIDA-AS'].forEach(function (k) {
      var gph = R.graphs[k]; if (!gph) return;
      var row = document.createElement('tr');
      row.innerHTML = '<td>' + (NAMES[k] || k) + '</td><td class="num">' + fmtInt(gph.n) + '</td><td class="num">' + fmtInt(gph.m) + '</td><td class="num">' + fmtInt(gph.hops) + '</td>';
      body.appendChild(row);
    });
  }

  // ------------------------------------------------------------------ references
  function references() {
    var list = (window.SP_DATA || {}).refs || [], ol = $('#refs'), q = $('#refs-q'), count = $('#refs-count');
    list.forEach(function (r) {
      var li = document.createElement('li'), body = document.createElement('span'), n = document.createElement('span');
      n.className = 'num'; n.textContent = '[' + r.n + ']';
      r.runs.forEach(function (run) { var text = run[0].replace(/, doi: \S+\.$/, '.').replace(/\. \[Online\]\. Available: \S+\.$/, '.'); var e = document.createElement(run[1] ? 'em' : 'span'); e.textContent = text; body.appendChild(e); });
      var href = r.doi ? 'https://doi.org/' + r.doi : r.url;
      if (href) { body.appendChild(document.createTextNode(' ')); var a = document.createElement('a'); a.href = href; a.rel = 'noopener'; a.textContent = r.doi ? 'doi:' + r.doi : 'link'; body.appendChild(a); }
      li.appendChild(n); li.appendChild(body); li.dataset.text = (body.textContent + ' ' + r.year).toLowerCase(); ol.appendChild(li);
    });
    function filter() { var needle = q.value.trim().toLowerCase(), shown = 0; $$('li', ol).forEach(function (li) { var ok = !needle || li.dataset.text.indexOf(needle) >= 0; li.hidden = !ok; if (ok) shown++; }); count.textContent = shown + ' of ' + list.length; }
    q.addEventListener('input', filter); filter();
  }

  // ------------------------------------------------------------------ route rail, and the same position in the top bar
  function rail() {
    var items = $$('#rail li'), targets = items.map(function (li) { return $($('a', li).getAttribute('href')); }), ol = $('#rail');
    var nav = $('.bar nav'), links = $$('a[href^="#"]', nav), ind = document.createElement('i'), was = -1;
    ind.className = 'bar__ind'; ind.setAttribute('aria-hidden', 'true'); nav.appendChild(ind);
    function point(here, moved) {
      var id = '#' + targets[here].id, cur = null;
      links.forEach(function (a) { if (a.getAttribute('href') === id) { a.setAttribute('aria-current', 'location'); cur = a; } else a.removeAttribute('aria-current'); });
      ind.style.opacity = cur ? '1' : '0';
      if (cur) {
        ind.style.transform = 'translateX(' + (cur.offsetLeft + 12) + 'px) scaleX(' + (Math.max(8, cur.offsetWidth - 24) / 100).toFixed(3) + ')';
        if (moved && nav.scrollWidth > nav.clientWidth + 4) nav.scrollTo({ left: Math.max(0, cur.offsetLeft - 24), behavior: still ? 'auto' : 'smooth' });
      }
      // the number plate of a section settles once, when the reader arrives at it
      var plate = $('.kicker .plate', targets[here]);
      if (plate && moved && was >= 0 && !plate.classList.contains('stamp')) plate.classList.add('stamp');
    }
    function update(ev) {
      var y = window.scrollY + window.innerHeight * 0.4, here = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top + window.scrollY <= y) here = i; });
      items.forEach(function (li, i) { li.classList.toggle('passed', i < here); li.classList.toggle('here', i === here); });
      var next = targets[here + 1], a = targets[here].getBoundingClientRect().top + window.scrollY, b = next ? next.getBoundingClientRect().top + window.scrollY : document.body.scrollHeight;
      ol.style.setProperty('--progress', ((here + Math.max(0, Math.min(1, (y - a) / (b - a)))) / (items.length - 1)).toFixed(4));
      if (here !== was || (ev && ev.type === 'resize')) { point(here, here !== was); was = here; }
    }
    window.addEventListener('scroll', update, { passive: true }); window.addEventListener('resize', update); update();
  }

  function safely(name, fn) { try { fn(); } catch (err) { console.error(name + ' failed:', err); } }
  function boot() {
    safely('values', fillValues); safely('rail', rail); safely('hero', hero); safely('references', references); safely('bars', ssspBars);
    safely('charts', function () { chartP2P(); chartScale(); chartDyn(); netTable(); });
    safely('relax', relax);
    // the heavier demos are set up when they come near the viewport
    [['#race', race], ['#queues', frontier], ['#failures', failures]].forEach(function (d) {
      if (!('IntersectionObserver' in window)) { safely(d[0], d[1]); return; }
      var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); safely(d[0], d[1]); } }, { rootMargin: '600px 0px' });
      io.observe($(d[0]));
    });
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot); else boot();
})();
