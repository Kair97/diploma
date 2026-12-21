/* Builds the data files of the site.
 *   node tools/build_data.js
 * Input : tools/raw/astana.json   (OpenStreetMap extract, Overpass API; (c) OpenStreetMap contributors, ODbL)
 *         ../results/summary.json (measurements of the thesis)
 * Output: data/astana.js, data/results.js
 * The street network is reduced to its intersections (shape points become edge geometry), preprocessed into a
 * contraction hierarchy with the same engine the page uses, and every algorithm is cross-checked before writing. */
'use strict';
const fs = require('fs');
const path = require('path');
require('../js/engine.js');
const SP = globalThis.SP;

const ROOT = path.join(__dirname, '..');
const CLASS = { motorway: 0, trunk: 0, motorway_link: 0, trunk_link: 0, primary: 1, primary_link: 1, secondary: 2, secondary_link: 2,
  tertiary: 3, tertiary_link: 3, unclassified: 4, residential: 4, living_street: 4 };
const SPEED_KMH = [80, 60, 50, 40, 30];                 // free-flow speed per class
const PLACES = [
  ['aitu', 'Astana IT University', 51.0908607, 71.4184149],
  ['baiterek', 'Baiterek', 51.1232099, 71.4287898],
  ['khanshatyr', 'Khan Shatyr', 51.1325048, 71.4038607],
  ['nurlyzhol', 'Nurly Zhol station', 51.1120143, 71.5288661],
  ['astana1', 'Astana-1 station', 51.1958965, 71.4099867],
  ['airport', 'Airport NQZ', 51.0258535, 71.4641981],
  ['nu', 'Nazarbayev University', 51.0920942, 71.3976567],
  ['arena', 'Astana Arena', 51.1083923, 71.4028672],
  ['mosque', 'Hazrat Sultan Mosque', 51.1254495, 71.4721422],
  ['opera', 'Astana Opera', 51.1354596, 71.4106592]
];

function b64(arr) { return Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength).toString('base64'); }

// ------------------------------------------------------------------ 1. read OSM
const osm = JSON.parse(fs.readFileSync(path.join(__dirname, 'raw', 'astana.json'), 'utf8'));
const ll = new Map(), ways = [];
for (const e of osm.elements) {
  if (e.type === 'node') ll.set(e.id, [e.lat, e.lon]);
  else if (e.type === 'way' && e.tags && CLASS[e.tags.highway] !== undefined) ways.push(e);
}
// raw segments between consecutive OSM nodes
const idOf = new Map(); const rawLL = [];
const nid = (osmId) => { let i = idOf.get(osmId); if (i === undefined) { i = rawLL.length; idOf.set(osmId, i); rawLL.push(ll.get(osmId)); } return i; };
const segKey = new Set(); let segs = [];
for (const w of ways) for (let i = 0; i + 1 < w.nodes.length; i++) {
  if (!ll.has(w.nodes[i]) || !ll.has(w.nodes[i + 1])) continue;
  const a = nid(w.nodes[i]), b = nid(w.nodes[i + 1]); if (a === b) continue;
  const k = a < b ? a + ':' + b : b + ':' + a; if (segKey.has(k)) continue; segKey.add(k);
  segs.push([a, b, CLASS[w.tags.highway]]);
}
let N = rawLL.length;
console.log('OSM: ways', ways.length, 'nodes', N, 'segments', segs.length);

// ------------------------------------------------------------------ 2. largest component
{
  const adj = Array.from({ length: N }, () => []);
  segs.forEach(([a, b]) => { adj[a].push(b); adj[b].push(a); });
  const comp = new Int32Array(N).fill(-1); let best = -1, bestSize = 0, c = 0;
  for (let s = 0; s < N; s++) { if (comp[s] >= 0) continue; const st = [s]; comp[s] = c; let size = 0;
    while (st.length) { const v = st.pop(); size++; for (const u of adj[v]) if (comp[u] < 0) { comp[u] = c; st.push(u); } }
    if (size > bestSize) { bestSize = size; best = c; } c++; }
  segs = segs.filter(([a]) => comp[a] === best);
  console.log('largest component:', bestSize, 'of', N, 'nodes;', c, 'components');
}

// ------------------------------------------------------------------ 3. projection (metres, y pointing south), 1 m grid
let latMin = 90, latMax = -90, lonMin = 180, lonMax = -180;
segs.forEach(([a, b]) => [a, b].forEach((v) => { const [la, lo] = rawLL[v]; latMin = Math.min(latMin, la); latMax = Math.max(latMax, la); lonMin = Math.min(lonMin, lo); lonMax = Math.max(lonMax, lo); }));
const kx = Math.cos((latMin + latMax) / 2 * Math.PI / 180) * 111320, ky = 110540, UNIT = 1;
const px = (v) => Math.round((rawLL[v][1] - lonMin) * kx / UNIT), py = (v) => Math.round((latMax - rawLL[v][0]) * ky / UNIT);
const widthU = Math.round((lonMax - lonMin) * kx / UNIT), heightU = Math.round((latMax - latMin) * ky / UNIT);
if (widthU > 65535 || heightU > 65535) throw new Error('extent too large for 16-bit coordinates');

// ------------------------------------------------------------------ 4. contract shape points (degree 2) into edge geometry
const inc = Array.from({ length: N }, () => []);
segs.forEach((s, i) => { inc[s[0]].push(i); inc[s[1]].push(i); });
const keep = new Uint8Array(N);
for (let v = 0; v < N; v++) if (inc[v].length && inc[v].length !== 2) keep[v] = 1;
let chains;
for (let pass = 0; pass < 8; pass++) {
  chains = []; const used = new Uint8Array(segs.length);
  const walk = (start, si) => {
    const pts = [start]; let prev = start, cur = segs[si][0] === start ? segs[si][1] : segs[si][0]; used[si] = 1;
    const cls = segs[si][2];
    while (!keep[cur]) { pts.push(cur); const nxt = inc[cur][0] !== si && !used[inc[cur][0]] ? inc[cur][0] : inc[cur][1]; if (used[nxt]) break; used[nxt] = 1; si = nxt; prev = cur; cur = segs[si][0] === prev ? segs[si][1] : segs[si][0]; }
    pts.push(cur); return { pts, cls };
  };
  for (let v = 0; v < N; v++) if (keep[v]) for (const si of inc[v]) if (!used[si]) chains.push(walk(v, si));
  let cyc = 0; for (let i = 0; i < segs.length; i++) if (!used[i]) { keep[segs[i][0]] = 1; cyc++; }   // isolated rings
  const seen = new Set(); let promoted = 0;
  for (const c of chains) {
    const a = c.pts[0], b = c.pts[c.pts.length - 1], k = a < b ? a + ':' + b : b + ':' + a;
    if (a === b || seen.has(k)) { if (c.pts.length > 2) { keep[c.pts[c.pts.length >> 1]] = 1; promoted++; } else c.drop = true; }
    seen.add(k);
  }
  if (!promoted && !cyc) break;
}
chains = chains.filter((c) => !c.drop && c.pts[0] !== c.pts[c.pts.length - 1]);
const gid = new Int32Array(N).fill(-1); let n = 0;
for (const c of chains) for (const v of [c.pts[0], c.pts[c.pts.length - 1]]) if (gid[v] < 0) gid[v] = n++;
if (n > 65535) throw new Error('too many vertices for 16-bit ids');
const nx = new Uint16Array(n), ny = new Uint16Array(n);
for (let v = 0; v < N; v++) if (gid[v] >= 0) { nx[gid[v]] = px(v); ny[gid[v]] = py(v); }
const m = chains.length, eu = new Uint32Array(m), ev = new Uint32Array(m), ew = new Uint32Array(m), elen = new Uint32Array(m), ecls = new Uint8Array(m);
const goff = new Uint32Array(m + 1), gxy = [];
chains.forEach((c, i) => {
  eu[i] = gid[c.pts[0]]; ev[i] = gid[c.pts[c.pts.length - 1]]; ecls[i] = c.cls;
  let len = 0;
  c.pts.forEach((v, j) => { gxy.push(px(v), py(v)); if (j) len += Math.hypot(px(v) - px(c.pts[j - 1]), py(v) - py(c.pts[j - 1])) * UNIT; });
  goff[i + 1] = gxy.length / 2;
  elen[i] = Math.max(1, Math.round(len));
  ew[i] = Math.max(1, Math.ceil(len / (SPEED_KMH[c.cls] / 3.6 / 10)));          // travel time in units of 0.1 s
});
const vmax = Math.max(...SPEED_KMH) / 3.6 / 10 / UNIT;                           // coordinate units per 0.1 s
console.log('graph: n =', n, 'm =', m, 'geometry points =', gxy.length / 2);

// ------------------------------------------------------------------ 5. contraction hierarchy + cross-checks
const g = SP.makeGraph(n, eu, ev, ew, Float32Array.from(nx), Float32Array.from(ny));
let t0 = Date.now();
const built = SP.chBuild(g);
const tail = Uint32Array.from(built.up.map((a) => a[0])), head = Uint32Array.from(built.up.map((a) => a[1]));
const wt = Uint32Array.from(built.up.map((a) => a[2])), mid = Int32Array.from(built.up.map((a) => a[3]));
const ch = SP.chLoad(n, built.rank, tail, head, wt, mid);
const chMs = Date.now() - t0;
console.log('hierarchy:', built.shortcuts, 'shortcuts,', built.up.length, 'upward arcs,', chMs, 'ms');
const lm = SP.buildLandmarks(g, 16, 0);
const wOf = new Map(); for (let i = 0; i < m; i++) { const k = Math.min(eu[i], ev[i]) * n + Math.max(eu[i], ev[i]); wOf.set(k, Math.min(wOf.get(k) || Infinity, ew[i])); }
const pathLen = (p) => { let s = 0; for (let i = 0; i + 1 < p.length; i++) { const k = Math.min(p[i], p[i + 1]) * n + Math.max(p[i], p[i + 1]); if (!wOf.has(k)) throw new Error('path uses a missing edge'); s += wOf.get(k); } return s; };
const R = SP.rng(7); let checks = 0, sums = { dijkstra: 0, bidirectional: 0, astar: 0, alt: 0, ch: 0 };
for (let q = 0; q < 400; q++) {
  const s = Math.floor(R() * n), t = Math.floor(R() * n), ref = SP.dijkstra(g, s, t);
  const res = { bidirectional: SP.bidirectional(g, s, t), astar: SP.astar(g, s, t, vmax), alt: SP.alt(g, s, t, lm), ch: SP.chQuery(ch, s, t) };
  sums.dijkstra += ref.settled;
  if (pathLen(ref.path) !== ref.d) throw new Error('dijkstra path');
  for (const k in res) { sums[k] += res[k].settled; checks++;
    if (res[k].d !== ref.d) throw new Error(k + ' distance mismatch ' + s + '->' + t + ': ' + res[k].d + ' vs ' + ref.d);
    if (pathLen(res[k].path) !== ref.d || res[k].path[0] !== s || res[k].path[res[k].path.length - 1] !== t) throw new Error(k + ' path mismatch'); }
}
{ // dynamic tree against recomputation
  const dyn = new SP.DynamicSPT(g, 0); const down = [];
  for (let q = 0; q < 300; q++) {
    if (down.length && R() < 0.4) { const e = down.pop(); dyn.setWeight(e, ew[e]); }
    else { const e = Math.floor(R() * m); if (dyn.w[dyn.arcA[e]] === SP.DOWN) continue; dyn.setWeight(e, SP.DOWN); down.push(e); }
    const ref = new SP.DynamicSPT(g, 0); ref.w.set(dyn.w); ref.recompute(); checks++;
    for (let v = 0; v < n; v++) if (ref.dist[v] !== dyn.dist[v]) throw new Error('dynamic tree mismatch at event ' + q);
  }
}
console.log('cross-checks passed:', checks, '| mean settled per query:', Object.fromEntries(Object.entries(sums).map(([k, v]) => [k, Math.round(v / 400)])));

// ------------------------------------------------------------------ 6. places
const places = PLACES.map(([id, name, lat, lon]) => {
  const x = (lon - lonMin) * kx / UNIT, y = (latMax - lat) * ky / UNIT; let best = 0, bd = Infinity;
  for (let v = 0; v < n; v++) { const d = Math.hypot(nx[v] - x, ny[v] - y); if (d < bd) { bd = d; best = v; } }
  console.log('  place', name.padEnd(24), 'snapped', Math.round(bd * UNIT), 'm');
  return { id, name, node: best, x: Math.round(x), y: Math.round(y) };
});

// ------------------------------------------------------------------ 6b. default view (drops the sparse outskirts), water, small-world graph
const pct = (arr, q) => { const s = Array.from(arr).sort((a, b) => a - b); return s[Math.floor(q * (s.length - 1))]; };
const view = [pct(nx, 0.02), pct(ny, 0.02), pct(nx, 0.98), pct(ny, 0.98)];
let water = { lines: [], polys: [] };
try {
  const wj = JSON.parse(fs.readFileSync(path.join(__dirname, 'raw', 'water.json'), 'utf8')), wll = new Map();
  for (const e of wj.elements) if (e.type === 'node') wll.set(e.id, [e.lat, e.lon]);
  const proj = (id) => { const p = wll.get(id); return [Math.round((p[1] - lonMin) * kx / UNIT), Math.round((latMax - p[0]) * ky / UNIT)]; };
  const simplify = (pts, tol) => { const keepP = [pts[0]]; for (let i = 1; i < pts.length - 1; i++) { const l = keepP[keepP.length - 1]; if (Math.hypot(pts[i][0] - l[0], pts[i][1] - l[1]) >= tol) keepP.push(pts[i]); } keepP.push(pts[pts.length - 1]); return keepP; };
  for (const e of wj.elements) {
    if (e.type !== 'way' || !e.tags) continue;
    const pts = e.nodes.filter((id) => wll.has(id)).map(proj); if (pts.length < 2) continue;
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]), diag = Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    if (e.tags.waterway === 'river') water.lines.push(simplify(pts, 25).flat());
    else if (e.tags.natural === 'water' && diag > 350) water.polys.push(simplify(pts, 20).flat());
  }
  console.log('water:', water.lines.length, 'river lines,', water.polys.length, 'polygons');
} catch (err) { console.log('water: none (' + err.message.slice(0, 40) + ')'); }

// small-world comparison network: random graph, hierarchy precomputed here because it takes seconds
const sw = SP.genRandom(1500, 3000, 3);
t0 = Date.now();
const swBuilt = SP.chBuild(sw), swMs = Date.now() - t0;
const swTail = Uint32Array.from(swBuilt.up.map((a) => a[0])), swHead = Uint32Array.from(swBuilt.up.map((a) => a[1]));
const swW = Uint32Array.from(swBuilt.up.map((a) => a[2])), swMid = Int32Array.from(swBuilt.up.map((a) => a[3]));
{ const c = SP.chLoad(sw.n, swBuilt.rank, swTail, swHead, swW, swMid), l = SP.buildLandmarks(sw, 16, 0);
  for (let q = 0; q < 300; q++) { const s = Math.floor(R() * sw.n), t = Math.floor(R() * sw.n), ref = SP.dijkstra(sw, s, t).d;
    if (SP.chQuery(c, s, t).d !== ref || SP.bidirectional(sw, s, t).d !== ref || SP.alt(sw, s, t, l).d !== ref) throw new Error('small-world mismatch'); } }
console.log('small-world: n =', sw.n, 'm =', sw.m, 'shortcuts', swBuilt.shortcuts, 'in', swMs, 'ms (Astana:', built.shortcuts, ')');

// ------------------------------------------------------------------ 7. write
fs.mkdirSync(path.join(ROOT, 'data'), { recursive: true });
const U16 = (a) => { const o = Uint16Array.from(a); for (let i = 0; i < a.length; i++) if (o[i] !== a[i]) throw new Error('16-bit overflow'); return b64(o); };
const out = {
  name: 'Astana', n, m, unit: UNIT, width: widthU, height: heightU, vmax, speedKmh: SPEED_KMH,
  view, water, chMs, bbox: { latMin, latMax, lonMin, lonMax }, osmTimestamp: osm.osm3s.timestamp_osm_base, shortcuts: built.shortcuts, places,
  nx: b64(nx), ny: b64(ny), eu: U16(eu), ev: U16(ev), ew: U16(ew), elen: U16(elen), ecls: b64(ecls), goff: b64(goff), gxy: U16(gxy),
  chRank: U16(built.rank), chTail: U16(tail), chHead: U16(head), chW: b64(wt), chMid: b64(mid)
};
fs.writeFileSync(path.join(ROOT, 'data', 'astana.js'), '/* Street network of Astana. Map data (c) OpenStreetMap contributors, ODbL 1.0. Generated by tools/build_data.js */\nwindow.SP_DATA = window.SP_DATA || {};\nwindow.SP_DATA.astana = ' + JSON.stringify(out) + ';\n');
const swOut = { name: 'Small-world random graph', n: sw.n, m: sw.m, shortcuts: swBuilt.shortcuts, chMs: swMs,
  x: Array.from(sw.x, (v) => Math.round(v * 10000)), y: Array.from(sw.y, (v) => Math.round(v * 10000)),
  eu: U16(sw.eu), ev: U16(sw.ev), ew: U16(sw.ew), chRank: U16(swBuilt.rank), chTail: U16(swTail), chHead: U16(swHead), chW: b64(swW), chMid: b64(swMid) };
fs.writeFileSync(path.join(ROOT, 'data', 'smallworld.js'), '/* Random small-world comparison network with its contraction hierarchy. Generated by tools/build_data.js */\nwindow.SP_DATA = window.SP_DATA || {};\nwindow.SP_DATA.smallworld = ' + JSON.stringify(swOut) + ';\n');
const summary = JSON.parse(fs.readFileSync(path.join(ROOT, '..', 'results', 'summary.json'), 'utf8'));
fs.writeFileSync(path.join(ROOT, 'data', 'results.js'), '/* Measurements of the thesis (results/summary.json). Generated by tools/build_data.js */\nwindow.SP_DATA = window.SP_DATA || {};\nwindow.SP_DATA.results = ' + JSON.stringify(summary, (k, v) => typeof v === 'number' && !Number.isInteger(v) ? Number(v.toPrecision(6)) : v) + ';\n');
for (const f of ['astana.js', 'smallworld.js', 'results.js']) console.log('wrote data/' + f, Math.round(fs.statSync(path.join(ROOT, 'data', f)).size / 1024) + ' kB');
