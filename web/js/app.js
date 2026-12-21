/* Page behaviour: hero map, the race, the frontier demo, link failures, charts, reference list. */
(function () {
  'use strict';
  var SP = window.SP, NET = window.NET, T = NET.THEME, R = (window.SP_DATA || {}).results, fmtInt = NET.fmtInt, fmtTime = NET.fmtTime;
  var $ = function (s, el) { return (el || document).querySelector(s); }, $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function onVisible(el, cb) {
    if (!('IntersectionObserver' in window)) { cb(); return; }
    var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); cb(); } }, { threshold: 0.15 });
    io.observe(el);
  }
  function sig(x) { if (x <= 0) return '0'; var k = Math.floor(Math.log10(x)), v = Number(x.toPrecision(2)); return v >= 10 ? fmtInt(v) : v.toFixed(Math.max(0, 1 - k)); }
  function pathTo(parent, s, t) { var p = []; for (var v = t; v !== -1; v = parent[v]) { p.push(v); if (v === s) break; } return p.reverse(); }
  function press(a, b) { a.setAttribute('aria-pressed', 'true'); b.setAttribute('aria-pressed', 'false'); }
  function svg(tag, attrs, parent) { var e = document.createElementNS('http://www.w3.org/2000/svg', tag); for (var k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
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
    'RGG-256k': 'Geometric 262k', 'BA-16k': 'Scale-free 16k', 'GNM-16k': 'Random 16k', 'BA-256k': 'Scale-free 262k', 'GNM-256k': 'Random 262k' };
  function fillValues() {
    var A = window.SP_DATA.astana, S = window.SP_DATA.smallworld, V = {};
    V.astanaSize = fmtInt(A.n) + ' crossings · ' + fmtInt(A.m) + ' road sections'; V.astanaN = fmtInt(A.n) + ' vertices'; V.smallN = fmtInt(S.n) + ' vertices';
    V.refs = String((window.SP_DATA.refs || []).length || 81);
    V.osmDate = new Date(A.osmTimestamp).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
    if (R) {
      var road = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'NY-t', 'BAY-t', 'COL-t', 'FLA-t'], ch = road.map(function (g) { return R.p2p[g].algos.ch.speedup; });
      var dyn = Object.keys(R.dynamic).map(function (g) { return R.dynamic[g]['tree_link/fail'].speedup_of_means; });
      var sc = R.scale.gnm.dijkstra_binary, ks = Object.keys(sc).map(Number).sort(function (a, b) { return a - b; });
      V.flaChScan = fmtInt(R.p2p['FLA-d'].algos.ch.settled); V.flaDijScan = fmtInt(R.p2p['FLA-d'].algos.dijkstra.settled); V.flaChSpeed = sig(R.p2p['FLA-d'].algos.ch.speedup);
      V.chLo = sig(Math.min.apply(null, ch)); V.chHi = sig(Math.max.apply(null, ch));
      V.dynLo = sig(Math.min.apply(null, dyn)); V.dynHi = sig(Math.max.apply(null, dyn));
      V.flaPeak = fmtInt(R.queue['FLA-d'].peak_median); V.gnmPeakPct = Math.round(100 * R.queue['GNM-1M'].peak_frac);
      V.gnmRadix = (R.sssp['GNM-1M'].dijkstra_binary.ms / R.sssp['GNM-1M'].dijkstra_radix.ms).toFixed(1);
      V.scaleFactor = Math.round(sc[ks[ks.length - 1]].ns_per_arc / sc[ks[0]].ns_per_arc);
    }
    $$('[data-v]').forEach(function (el) { var k = el.getAttribute('data-v'); if (V[k] !== undefined) el.textContent = V[k]; });
    var site = window.SITE || {};
    $$('[data-site]').forEach(function (el) { var k = el.getAttribute('data-site'), val = site[k]; if (val) el.textContent = Array.isArray(val) ? val.join(', ') : val; });
  }

  // ------------------------------------------------------------------ hero: isochrones and a route
  function hero() {
    var net = NET.astana(), g = net.g, view = new MapView($('#hero-map'), net, { pad: 4, cover: true });
    var places = net.places, start = places[0].node, startName = places[0].name, dest = -1, destName = '', mode = 'to';
    var tree, tr, shown = 0, routePts = null, routeFrac = 0, raf = 0, tour = 0, tourIdx = 0, touched = false;
    $('#hero-ramp').innerHTML = T.tint.map(function (c) { return '<i style="background:' + c + '"></i>'; }).join('');
    function compute() { tree = SP.dijkstra(g, start); tr = { order: tree.order, par: new Int32Array(tree.order.length), dk: new Uint32Array(tree.order.length), side: null, chords: false, band: net.band };
      for (var i = 0; i < tree.order.length; i++) { tr.par[i] = tree.parent[tree.order[i]]; tr.dk[i] = tree.dist[tree.order[i]]; } }
    function repaint() { view.clear(); view.paintTrace(tr, 0, shown); if (routePts) { routePts = view.pathPoints(pathTo(tree.parent, start, dest)); view.drawRoute(routePts, routeFrac); } }
    view.onRedraw = repaint;
    function readout() {
      var el = $('#hero-readout');
      if (dest < 0 || tree.dist[dest] === SP.INF) { el.innerHTML = 'Travel times from <strong>' + startName + '</strong> to every crossing: ' + fmtInt(shown) + ' of ' + fmtInt(g.n) + ' settled.'; return; }
      var p = pathTo(tree.parent, start, dest);
      el.innerHTML = '<strong>' + startName + ' → ' + destName + '</strong> &nbsp; ' + fmtTime(tree.dist[dest]) + ' &nbsp; ' + NET.pathKm(net, p).toFixed(1) + ' km &nbsp; ' + (p.length - 1) + ' road sections';
    }
    function setDest(node, name) {
      dest = node; destName = name; view.pinNode('to', node, 'to', name);
      routePts = view.pathPoints(pathTo(tree.parent, start, dest)); routeFrac = still ? 1 : 0; readout();
      var t0 = performance.now();
      (function draw(now) { routeFrac = still ? 1 : Math.min(1, (now - t0) / 700); view.clear('top'); view.drawRoute(routePts, routeFrac); if (routeFrac < 1) requestAnimationFrame(draw); })(t0);
    }
    function nearestPlace(node) { var best = null, bd = 900; places.forEach(function (p) { var d = Math.hypot(g.x[p.node] - g.x[node], g.y[p.node] - g.y[node]); if (d < bd) { bd = d; best = p; } }); return best; }
    function spread(seconds, then) {
      cancelAnimationFrame(raf); shown = 0; routePts = null; view.clear(); view.unpin('to'); dest = -1;
      view.pinNode('from', start, 'from', startName);
      if (still) { shown = tr.order.length; view.paintTrace(tr, 0, shown); readout(); then && then(); return; }
      var t0 = performance.now(), n = tr.order.length;
      (function frame(now) {
        var want = Math.min(n, Math.floor(n * Math.pow((now - t0) / (seconds * 1000), 1.15)));
        if (want > shown) { view.paintTrace(tr, shown, want); shown = want; readout(); }
        if (shown < n) raf = requestAnimationFrame(frame); else then && then();
      })(t0);
    }
    function startTour() {
      var stops = places.slice(1);
      (function next() { if (touched) return; var p = stops[tourIdx++ % stops.length]; setDest(p.node, p.name); tour = setTimeout(next, 3600); })();
    }
    view.el.addEventListener('click', function (ev) {
      touched = true; clearTimeout(tour);
      var node = view.pick(ev.clientX, ev.clientY), p = nearestPlace(node);
      if (mode === 'to') { if (shown < tr.order.length) { cancelAnimationFrame(raf); view.paintTrace(tr, shown, tr.order.length); shown = tr.order.length; } setDest(node, p ? p.name : 'Destination'); }
      else { var keep = dest, keepName = destName; start = node; startName = p ? p.name : 'Start'; compute(); spread(2.2, function () { if (keep >= 0) setDest(keep, keepName); }); }
    });
    var bTo = $('#hero-mode-to'), bFrom = $('#hero-mode-from');
    bTo.addEventListener('click', function () { mode = 'to'; press(bTo, bFrom); });
    bFrom.addEventListener('click', function () { mode = 'from'; press(bFrom, bTo); });
    var sel = $('#hero-dest');
    sel.innerHTML = '<option value="">Route to…</option>' + places.slice(1).map(function (p) { return '<option value="' + p.node + '">' + p.name + '</option>'; }).join('');
    sel.addEventListener('change', function () { if (sel.value === '') return; touched = true; clearTimeout(tour); if (shown < tr.order.length) { cancelAnimationFrame(raf); view.paintTrace(tr, shown, tr.order.length); shown = tr.order.length; } var p = places.filter(function (q) { return String(q.node) === sel.value; })[0]; setDest(p.node, p.name); });
    compute(); spread(4.6, startTour);
  }

  // ------------------------------------------------------------------ the race
  function race() {
    var lanes = $$('#race-grid .lane').map(function (el) { return { el: el, algo: el.getAttribute('data-algo'), view: null, tr: null, shown: 0, pts: null, frac: 0 }; });
    var net = NET.astana(), s = 0, t = 0, raf = 0, rnd = SP.rng(20261215), rate = 800, t0 = 0, started = false;
    var selFrom = $('#race-from'), selTo = $('#race-to'), board = $('#race-board'), LABEL = { dijkstra: 'Dijkstra', bidirectional: 'Bidirectional', astar: 'A*', alt: 'ALT', ch: 'Hierarchy' };
    lanes.forEach(function (L) {
      L.view = new MapView($('.map', L.el), net, { pad: 6 });
      L.view.onRedraw = function () { if (!L.tr) return; L.view.clear(); L.view.paintTrace(L.tr, 0, L.shown); if (L.frac > 0) { L.pts = L.view.pathPoints(L.tr.path); L.view.drawRoute(L.pts, L.frac); } };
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
    function go() {
      cancelAnimationFrame(raf);
      board.innerHTML = '';
      lanes.forEach(function (L) {
        var off = L.algo === 'astar' && !net.vmax;
        L.el.classList.toggle('off', off); L.shown = 0; L.frac = 0; L.pts = null; L.done = false;
        L.tr = off ? null : NET.run(net, L.algo, s, t);
        L.view.clear(); L.view.clearPins();
        $('.count b', L.el).textContent = '0'; $('.verdict', L.el).innerHTML = off ? 'No coordinates to aim at: same as Dijkstra' : '&nbsp;'; $('.time', L.el).textContent = '';
        if (off) return;
        if (L.algo === 'alt') NET.landmarks(net).nodes.forEach(function (u, i) { L.view.pinNode('lm' + i, u, 'lm'); });
        L.view.pinNode('from', s, 'from', lanes.indexOf(L) === 0 ? label(s, 'Start') : ''); L.view.pinNode('to', t, 'to', lanes.indexOf(L) === 0 ? label(t, 'Target') : '');
        var row = document.createElement('div'); row.className = 'board__row';
        row.innerHTML = '<span>' + LABEL[L.algo] + '</span><span class="board__bar"><i></i></span><span class="num">0</span>'; board.appendChild(row); L.row = row;
      });
      var base = lanes[0].tr.settled;
      rate = Math.max(90, base / 5.2); t0 = performance.now();
      if (still) { lanes.forEach(function (L) { if (L.tr) { L.shown = L.tr.settled; L.frac = 1; L.view.onRedraw(); finish(L, base); update(L, base); } }); return; }
      (function frame(now) {
        var want = Math.floor((now - t0) / 1000 * rate), busy = false;
        lanes.forEach(function (L) {
          if (!L.tr) return;
          var to = Math.min(L.tr.settled, want);
          if (to > L.shown) { L.view.paintTrace(L.tr, L.shown, to); L.shown = to; update(L, base); }
          if (L.shown < L.tr.settled) { busy = true; return; }
          if (!L.done) { L.done = true; L.doneAt = now; L.pts = L.view.pathPoints(L.tr.path); finish(L, base); }
          if (L.frac < 1) { L.frac = Math.min(1, (now - L.doneAt) / 600); L.view.clear('top'); L.view.drawRoute(L.pts, L.frac); busy = true; }
        });
        if (busy) raf = requestAnimationFrame(frame);
      })(t0);
    }
    function update(L, base) {
      $('.count b', L.el).textContent = fmtInt(L.shown);
      $('i', L.row).style.width = (100 * L.shown / base).toFixed(2) + '%'; $('.num', L.row).textContent = fmtInt(L.shown);
    }
    function finish(L, base) {
      var ratio = base / L.tr.settled;
      $('.verdict', L.el).textContent = L.algo === 'dijkstra' ? 'Baseline' : (ratio > 1.08 ? (ratio >= 10 ? Math.round(ratio) : ratio.toFixed(1)) + '× fewer vertices than Dijkstra' : (ratio < 0.93 ? (1 / ratio).toFixed(1) + '× more vertices than Dijkstra' : 'About the same as Dijkstra'));
      $('.time', L.el).textContent = net.roads ? fmtTime(L.tr.d) + ' · ' + NET.pathKm(net, L.tr.path).toFixed(1) + ' km' : 'cost ' + fmtInt(L.tr.d);
    }
    function setNet(which) {
      net = which === 'small' ? NET.small() : NET.astana();
      lanes.forEach(function (L) { L.tr = null; L.view.setNet(net); });
      var A = window.SP_DATA.astana, S = window.SP_DATA.smallworld;
      $('#race-foot').innerHTML = which === 'small'
        ? 'A random graph with ' + fmtInt(S.n) + ' vertices and ' + fmtInt(S.m) + ' links: no geometry, every vertex a few hops from every other. Preparing its hierarchy took <strong>' + (S.chMs / 1000).toFixed(1) + ' s</strong> and added <strong>' + Math.round(100 * S.shortcuts / S.m) + '%</strong> extra links; for the ' + fmtInt(A.n) + ' crossings of Astana it took ' + (A.chMs / 1000).toFixed(1) + ' s and ' + Math.round(100 * A.shortcuts / A.m) + '%. In the thesis experiments the preprocessing of a random graph with 262,144 vertices did not finish within the time limit.'
        : 'Travel times assume free-flow speeds by road class. Streets are treated as two-way, as in the thesis, where the preprocessing techniques are implemented for undirected networks.';
      fillSelects(); go();
    }
    selFrom.addEventListener('change', function () { s = selFrom.value === '' ? Math.floor(rnd() * net.g.n) : +selFrom.value; go(); });
    selTo.addEventListener('change', function () { t = selTo.value === '' ? Math.floor(rnd() * net.g.n) : +selTo.value; go(); });
    $('#race-random').addEventListener('click', function () { pair(); selFrom.value = selTo.value = ''; go(); });
    $('#race-replay').addEventListener('click', go);
    var bA = $('#race-net-astana'), bS = $('#race-net-small');
    bA.addEventListener('click', function () { press(bA, bS); setNet('astana'); });
    bS.addEventListener('click', function () { press(bS, bA); setNet('small'); });
    fillSelects();
    // a first frame that is complete at rest, then the animated run when the section scrolls into view
    lanes.forEach(function (L) { L.view.pinNode('from', s, 'from', ''); L.view.pinNode('to', t, 'to', ''); });
    onVisible($('#race-grid'), function () { if (!started) { started = true; go(); } });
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
      ctx.fillStyle = T.counter;
      for (var u = 0; u < g.n; u++) if (touch[u] >= 0 && touch[u] <= step && settleAt[u] >= step) { ctx.beginPath(); ctx.arc(S.view.X(g.x[u]), S.view.Y(g.y[u]), r, 0, 6.2832); ctx.fill(); }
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

  // ------------------------------------------------------------------ measured single-source times (bars with tabs)
  function ssspBars() {
    if (!R) return;
    var nets = [['FLA-d', 'Roads, Florida'], ['GRID-1000x1000', 'Grid'], ['GNM-1M', 'Random'], ['BA-1M', 'Scale-free'], ['RGG-1M', 'Geometric']];
    var algos = [['dijkstra_binary', 'Binary heap'], ['dijkstra_lazy', 'Lazy binary heap'], ['dijkstra_8ary', '8-ary heap'], ['dijkstra_pairing', 'Pairing heap'], ['dijkstra_radix', 'Radix heap'],
      ['dial', 'Dial buckets'], ['spfa_slf', 'SPFA + SLF'], ['bellman_ford', 'Bellman-Ford']];
    var tabs = $('#sssp-tabs'), box = $('#sssp-bars'), MAX = 3.2;
    box.innerHTML = algos.map(function (a) { return '<div class="bars__row"><span>' + a[1] + '</span><span class="bars__track"><i></i></span><span class="num"></span></div>'; }).join('');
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
  }

  // ------------------------------------------------------------------ link failures
  function failures() {
    var net = NET.astana(), g = net.g, view = new MapView($('#fail-map'), net, { pad: 4, cover: true }), root = net.places[0].node;
    var dyn = new SP.DynamicSPT(g, root), closed = [], fresh = [], busy = false, events = 0, repairedTotal = 0, rnd = SP.rng(77), steps = $$('#fail-steps li');
    function band(d) { return Math.min(5, Math.floor(d / net.band)); }
    function tree() {
      view.clear('ink'); var w = view.lineW(2.1);
      for (var u = 0; u < g.n; u++) if (dyn.parent[u] >= 0) view.paintLink(view.ink, dyn.parent[u], u, T.tint[band(dyn.dist[u])], w);
    }
    function overlay() {
      var ctx = view.top; view.clear('top');
      fresh.forEach(function (l) { view.paintLink(ctx, l[0], l[1], T.amber[1], view.lineW(7)); });
      fresh.forEach(function (l) { view.paintLink(ctx, l[0], l[1], T.tint[5], view.lineW(2.6)); });
      ctx.setLineDash([3, 4]); closed.forEach(function (e) { ctx.strokeStyle = T.ink; ctx.lineWidth = view.lineW(2.4); ctx.beginPath(); view.trace(ctx, e); ctx.stroke(); }); ctx.setLineDash([]);
    }
    view.onRedraw = function () { tree(); overlay(); };
    view.pinNode('root', root, 'from', 'Root');
    function subtreeSizes() { var size = new Uint32Array(g.n).fill(1), order = SP.dijkstra(g, root).order; for (var i = order.length - 1; i > 0; i--) { var v = order[i]; if (dyn.parent[v] >= 0) size[dyn.parent[v]] += size[v]; } return size; }
    function setSteps(k) { steps.forEach(function (li, i) { li.classList.toggle('on', i === k); }); }
    function close(e) {
      if (busy || e < 0 || closed.indexOf(e) >= 0) return;
      var old = dyn.parent.slice(), wasTree = dyn.isTreeEdge(e), res = dyn.setWeight(e, SP.DOWN), mid = view.edgeMid(e);
      closed.push(e); view.pin('x' + e, mid[0], mid[1], 'x'); events++;
      var cut = 0; res.subtree.forEach(function (u) { if (dyn.dist[u] === SP.INF) cut++; });
      repairedTotal += res.subtree.length;
      $('#fail-share').textContent = (100 * repairedTotal / (events * g.n)).toFixed(2) + '%';
      $('#fail-share-cap').textContent = 'of the network had to be recomputed per closure, averaged over your ' + events + (events === 1 ? ' closure' : ' closures') + '. A full recomputation is 100%.';
      $('#fail-readout').innerHTML = !wasTree ? '<strong>This street is not in the tree.</strong> Nothing to repair: the update costs constant time.'
        : '<strong>Tree link closed.</strong> Repaired ' + fmtInt(res.subtree.length) + ' of ' + fmtInt(g.n) + ' crossings (' + (100 * res.subtree.length / g.n).toFixed(2) + '%)' + (cut ? ', ' + fmtInt(cut) + ' of them now cut off' : '') + '. A recomputation would settle all ' + fmtInt(g.n) + '.';
      fresh = [];
      if (!wasTree || still) { res.repaired.forEach(function (u) { if (dyn.parent[u] >= 0) fresh.push([dyn.parent[u], u]); }); tree(); overlay(); setSteps(-1); return; }
      busy = true; setSteps(0);
      var t0 = performance.now(), sub = res.subtree, rep = res.repaired, a = 0, b = 0, w = view.lineW(2.6), d1 = Math.min(900, 250 + sub.length * 3), d2 = Math.min(1100, 300 + rep.length * 4);
      (function frame(now) {
        var el = now - t0;
        var wantA = Math.min(sub.length, Math.ceil(sub.length * el / d1));
        for (; a < wantA; a++) if (old[sub[a]] >= 0) view.paintLink(view.top, old[sub[a]], sub[a], T.amber[1], w);
        if (el > d1 + 250) {
          setSteps(el > d1 + 250 + d2 * 0.25 ? 2 : 1);
          var wantB = Math.min(rep.length, Math.ceil(rep.length * (el - d1 - 250) / d2));
          for (; b < wantB; b++) if (dyn.parent[rep[b]] >= 0) { view.paintLink(view.top, dyn.parent[rep[b]], rep[b], T.tint[5], w); fresh.push([dyn.parent[rep[b]], rep[b]]); }
        }
        if (a < sub.length || b < rep.length) requestAnimationFrame(frame);
        else setTimeout(function () { tree(); overlay(); busy = false; setSteps(-1); }, 500);
      })(t0);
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
      closed = []; fresh = []; tree(); overlay();
      $('#fail-readout').textContent = 'All streets reopened. Every street is tinted by its driving time from the root.';
    });
    tree();
  }

  // ------------------------------------------------------------------ charts
  function logScale(lo, hi, a, b) { var l0 = Math.log10(lo), l1 = Math.log10(hi); return function (v) { return a + (Math.log10(v) - l0) / (l1 - l0) * (b - a); }; }
  function chartP2P() {
    if (!R) return;
    var order = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'NY-t', 'BAY-t', 'COL-t', 'FLA-t', 'GRID-512x512', 'RGG-256k', 'BA-16k', 'GNM-16k', 'BA-256k', 'GNM-256k'].filter(function (g) { return R.p2p[g]; });
    var W = 640, rowH = 23, L = 128, Rr = 20, top = 34, H = top + order.length * rowH + 26, x = logScale(0.7, 20000, L, W - Rr);
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Speed-up of bidirectional search, ALT and contraction hierarchies over Dijkstra on fourteen networks' }, $('#chart-p2p'));
    [1, 10, 100, 1000, 10000].forEach(function (v) {
      svg('line', { x1: x(v), x2: x(v), y1: top - 6, y2: H - 22, stroke: v === 1 ? T.ink : T.rule, 'stroke-width': v === 1 ? 1.5 : 1 }, s);
      svg('text', { x: x(v), y: H - 8, 'text-anchor': 'middle' }, s).textContent = fmtInt(v) + '×';
    });
    var series = [['bidirectional', 'Bidirectional', T.ink, 'circle'], ['alt', 'ALT-16', T.tint[3], 'rect'], ['ch', 'Contraction hierarchy', T.route, 'diamond']];
    var lx = L; series.forEach(function (se) { mark(s, se[3], lx + 6, 14, se[2]); var tx = svg('text', { x: lx + 17, y: 18, 'class': 'lab' }, s); tx.textContent = se[1]; lx += 30 + se[1].length * 7.2; });
    order.forEach(function (gname, i) {
      var y = top + i * rowH + rowH / 2, a = R.p2p[gname].algos;
      if (i === 8 || i === 10) svg('line', { x1: 0, x2: W, y1: top + i * rowH, y2: top + i * rowH, stroke: T.rule, 'stroke-dasharray': '2 3' }, s);
      svg('text', { x: L - 12, y: y + 4, 'text-anchor': 'end', 'class': 'lab' }, s).textContent = NAMES[gname] || gname;
      var xs = series.filter(function (se) { return a[se[0]]; }).map(function (se) { return x(Math.max(0.75, a[se[0]].speedup)); });
      svg('line', { x1: Math.min.apply(null, xs), x2: Math.max.apply(null, xs), y1: y, y2: y, stroke: T.rule, 'stroke-width': 2 }, s);
      series.forEach(function (se) {
        if (!a[se[0]]) return;
        var m = mark(s, se[3], x(Math.max(0.75, a[se[0]].speedup)), y, se[2]);
        tip(m, (NAMES[gname] || gname) + ' · ' + se[1] + ': ' + sig(a[se[0]].speedup) + '× (' + fmtInt(a[se[0]].settled) + ' vertices scanned)');
      });
    });
  }
  function mark(s, shape, x, y, color) {
    var common = { fill: color, stroke: T.sheet, 'stroke-width': 1.5 };
    if (shape === 'circle') return svg('circle', Object.assign({ cx: x, cy: y, r: 5.5 }, common), s);
    if (shape === 'rect') return svg('rect', Object.assign({ x: x - 5, y: y - 5, width: 10, height: 10 }, common), s);
    return svg('path', Object.assign({ d: 'M' + x + ' ' + (y - 7) + 'l7 7l-7 7l-7 -7z' }, common), s);
  }
  function chartScale() {
    if (!R) return;
    var fam = R.scale.gnm, series = [['dijkstra_binary', 'Binary heap', T.ink], ['dijkstra_radix', 'Radix heap', '#0a6648'], ['dial', 'Dial buckets', T.tint[3]], ['spfa_slf', 'SPFA + SLF', T.counter]];
    var W = 640, H = 300, L = 46, Rr = 118, top = 16, bot = 34, ns = Object.keys(fam.dijkstra_binary).map(Number).sort(function (a, b) { return a - b; });
    var x = logScale(ns[0], ns[ns.length - 1], L, W - Rr), y = logScale(6, 200, H - bot, top);
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Running time per arc against the number of vertices for four algorithms' }, $('#chart-scale'));
    [10, 20, 50, 100, 200].forEach(function (v) { svg('line', { x1: L, x2: W - Rr, y1: y(v), y2: y(v), stroke: T.rule }, s); svg('text', { x: L - 8, y: y(v) + 4, 'text-anchor': 'end' }, s).textContent = v; });
    svg('text', { x: L + 8, y: top + 12, 'class': 'halo' }, s).textContent = 'nanoseconds per arc';
    ns.forEach(function (n) { svg('text', { x: x(n), y: H - 12, 'text-anchor': 'middle' }, s).textContent = n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : Math.round(n / 1000) + 'k'; });
    var ends = [];
    series.forEach(function (se) {
      var d = fam[se[0]], pts = ns.filter(function (n) { return d[n]; }).map(function (n) { return [x(n), y(d[n].ns_per_arc), n, d[n].ns_per_arc]; });
      svg('path', { d: pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(''), fill: 'none', stroke: se[2], 'stroke-width': 2.4, 'stroke-linejoin': 'round' }, s);
      pts.forEach(function (p) { var c = svg('circle', { cx: p[0], cy: p[1], r: 4, fill: se[2], stroke: T.sheet, 'stroke-width': 1.5 }, s); tip(c, se[1] + ', n = ' + fmtInt(p[2]) + ': ' + p[3].toFixed(1) + ' ns per arc'); });
      ends.push({ y: pts[pts.length - 1][1], label: se[1], color: se[2] });
    });
    ends.sort(function (a, b) { return a.y - b.y; });
    for (var i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 15) ends[i].y = ends[i - 1].y + 15;       // keep end labels apart
    ends.forEach(function (e) { var t = svg('text', { x: W - Rr + 10, y: e.y + 4, 'class': 'lab' }, s); t.textContent = e.label; t.setAttribute('fill', T.ink); svg('rect', { x: W - Rr + 2, y: e.y - 4, width: 5, height: 8, fill: e.color }, s); });
  }
  function chartDyn() {
    if (!R) return;
    var order = ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'GRID-1000x1000', 'RGG-1M', 'GNM-1M', 'BA-1M'].filter(function (g) { return R.dynamic[g]; });
    var W = 640, rowH = 27, L = 128, Rr = 214, top = 8, H = top + order.length * rowH + 28, x = logScale(1, 200000, L, W - Rr);
    var s = svg('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': 'Mean speed-up of the incremental repair over recomputation on eight networks' }, $('#chart-dyn'));
    [1, 10, 100, 1000, 10000, 100000].forEach(function (v) { svg('line', { x1: x(v), x2: x(v), y1: top, y2: H - 24, stroke: v === 1 ? T.ink : T.rule, 'stroke-width': v === 1 ? 1.5 : 1 }, s); svg('text', { x: x(v), y: H - 8, 'text-anchor': 'middle' }, s).textContent = fmtInt(v) + '×'; });
    order.forEach(function (gname, i) {
      var d = R.dynamic[gname]['tree_link/fail'], y = top + i * rowH + 5;
      svg('text', { x: L - 12, y: y + 12, 'text-anchor': 'end', 'class': 'lab' }, s).textContent = NAMES[gname] || gname;
      var bar = svg('rect', { x: x(1), y: y, width: Math.max(2, x(d.speedup_of_means) - x(1)), height: 15, fill: i >= 6 ? T.route : T.tint[4] }, s);
      tip(bar, (NAMES[gname] || gname) + ': repair ' + d.inc_mean_us.toFixed(1) + ' µs, recomputation ' + (d.full_mean_us / 1000).toFixed(0) + ' ms');
      svg('text', { x: x(d.speedup_of_means) + 8, y: y + 12, 'class': 'halo' }, s).textContent = sig(d.speedup_of_means) + '× · ' + fmtInt(d.aff_mean) + ' vertices affected';
    });
  }
  function netTable() {
    if (!R) return;
    var body = $('#net-table tbody');
    ['NY-d', 'BAY-d', 'COL-d', 'FLA-d', 'GRID-1000x1000', 'GNM-1M', 'BA-1M', 'RGG-1M'].forEach(function (k) {
      var gph = R.graphs[k], tr = document.createElement('tr');
      tr.innerHTML = '<td>' + (NAMES[k] || k) + '</td><td class="num">' + fmtInt(gph.n) + '</td><td class="num">' + fmtInt(gph.m) + '</td><td class="num">' + fmtInt(gph.hops) + '</td>';
      body.appendChild(tr);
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

  // ------------------------------------------------------------------ route rail
  function rail() {
    var items = $$('#rail li'), targets = items.map(function (li) { return $($('a', li).getAttribute('href')); }), ol = $('#rail');
    function update() {
      var y = window.scrollY + window.innerHeight * 0.4, here = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top + window.scrollY <= y) here = i; });
      items.forEach(function (li, i) { li.classList.toggle('passed', i < here); li.classList.toggle('here', i === here); });
      var next = targets[here + 1], a = targets[here].getBoundingClientRect().top + window.scrollY, b = next ? next.getBoundingClientRect().top + window.scrollY : document.body.scrollHeight;
      ol.style.setProperty('--progress', ((here + Math.max(0, Math.min(1, (y - a) / (b - a)))) / (items.length - 1)).toFixed(4));
    }
    window.addEventListener('scroll', update, { passive: true }); window.addEventListener('resize', update); update();
  }

  function safely(name, fn) { try { fn(); } catch (err) { console.error(name + ' failed:', err); } }
  function boot() {
    safely('values', fillValues); safely('rail', rail); safely('hero', hero); safely('references', references); safely('bars', ssspBars);
    safely('charts', function () { chartP2P(); chartScale(); chartDyn(); netTable(); });
    // the heavier demos are set up when they come near the viewport
    [['#race', race], ['#queues', frontier], ['#failures', failures]].forEach(function (d) {
      if (!('IntersectionObserver' in window)) { safely(d[0], d[1]); return; }
      var io = new IntersectionObserver(function (en) { if (en[0].isIntersecting) { io.disconnect(); safely(d[0], d[1]); } }, { rootMargin: '600px 0px' });
      io.observe($(d[0]));
    });
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(boot); else boot();
})();
