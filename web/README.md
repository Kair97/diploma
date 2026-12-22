# Thesis site: Shortest paths in network systems

An interactive presentation of the thesis. The algorithms run live in the browser on the real street network of
Astana (8,191 crossings, 12,057 road sections from OpenStreetMap) and on a small-world comparison graph; the
measured results come straight from `../results/summary.json`.

## Open it

Double-click `index.html`. Nothing needs to be installed and no internet connection is needed: fonts, map data and
scripts are all in this folder. (For the links to the code and tables in the footer to work, keep the folder inside
`Diploma/`.)

To serve it locally instead:

```
python -m http.server 8765 --directory ..
```

and open http://localhost:8765/web/.

## Put your names on it

Edit `data/site.js` (students, supervisor, year). The file is three lines.

## What is on the page

| Section | What it shows | Live or measured |
|---|---|---|
| Start | The map is drawn, Dijkstra's algorithm spreads from AITU over Astana, streets are tinted by driving time, a route is driven to a clicked point | live |
| 01 Race | Dijkstra, bidirectional, A*, ALT and a contraction hierarchy answering the same query side by side, on one timeline that can be paused and dragged | live |
| 02 Queues | How relaxation works, step by step on eight crossings; size of the priority queue on a street network and on a small-world graph; measured running times per queue | live + thesis Table 3.1 |
| 03 Failures | Close a street: the shortest path tree is repaired with the algorithm of thesis Section 2.4 | live + thesis Tables 3.5 and 3.6 |
| 04 Results | Speed-ups, scaling, dynamic repair, decision table | thesis Chapter 3 |
| 05 Method | Verification, networks, machine, limits | thesis Section 2.5 |
| 06 Sources | The 81 references with DOI links and a filter | thesis reference list |

## Presenting it

- **Start:** any click or key ends the opening sequence at its last frame.
- **Race timeline:** press Pause, then drag the handle, or focus it and use the arrow keys (one hundredth of the race;
  with Shift one settled vertex; Page Up / Page Down a tenth; Home / End). The ticks under the line show where each
  search finished.
- **How relaxation works:** Step and Back move one operation of Dijkstra's algorithm at a time; Play runs all 22.
- With "reduce motion" switched on in the operating system every demo shows its final state at once; the timeline
  and the Step buttons still work.

## Files

```
index.html            page
css/style.css         design tokens are in the :root block at the top
js/engine.js          the algorithms (JavaScript port of ../src/*.hpp); also used by the build script
js/map.js             network loading and map drawing
js/app.js             the demos, charts and reference list
data/*.js             generated data (do not edit, except site.js)
fonts/                Overpass, Overpass Mono, Source Serif 4 (SIL Open Font License)
assets/Thesis.pdf     copy of ../thesis/output/Thesis.pdf
tools/                build scripts and the raw OpenStreetMap extract
```

## Rebuild the data

Needed only if the experiments are re-run or the map should be refreshed.

```
node tools/build_data.js          # graph, contraction hierarchy, results; cross-checks every algorithm first
python tools/export_refs.py       # reference list
copy ..\thesis\output\Thesis.pdf assets\Thesis.pdf
```

`build_data.js` refuses to write the data unless all algorithms agree with Dijkstra on 400 random queries and the
dynamic tree agrees with recomputation after 300 random closures.

To refresh the map, replace `tools/raw/astana.json` with a new Overpass API extract (the query is the `highway`
filter listed at the top of `build_data.js`, bounding box 51.02,71.26,51.24,71.62).

## Put it online

It is a static site, so any static host works. Two free options:

- **GitHub Pages:** push the `Diploma` folder to a repository, then Settings → Pages → deploy from the main branch;
  the site is at `https://<user>.github.io/<repo>/web/`.
- **Netlify Drop:** drag the `web` folder onto https://app.netlify.com/drop (the footer links to code and tables will
  not work there, because they point outside the folder).

## Honest notes

- Travel times use free-flow speeds per road class (80/60/50/40/30 km/h) and treat every street as two-way, as the
  thesis does for the preprocessing techniques. Routes are plausible, not navigation-grade.
- Places are snapped to the nearest crossing of the simplified network, up to about 400 m away.
- Map data © OpenStreetMap contributors, Open Database License. Keep the credit in the footer.
