# Development and analysis of algorithms for finding shortest paths in network systems

Diploma thesis, Astana IT University, 2027.
Team: Kairzhan, Abdurroshid, Alim. Supervisor: Nurlan Ismailov.

> Желілік жүйелердегі ең қысқа жолдарды табуға арналған алгоритмдерді әзірлеу және талдау
> Разработка и анализ алгоритмов для поиска кратчайших путей в сетевых системах

Routers, maps and network controllers keep asking one question: what is the cheapest way from here to there?
This repository contains a framework with ten single-source algorithms, five point-to-point techniques and a
dynamic shortest path tree, the experiments that compare them on real and synthetic networks, the thesis text, and
an interactive site that shows the algorithms running on the street network of Astana.

## What we found

| Question | Result |
|---|---|
| Which priority queue is best for Dijkstra? | None everywhere. On road networks no queue is measurably faster than a plain binary heap; on networks of small diameter, including a measured router-level map of the Internet, a radix heap is about 2.8 times faster. |
| Can Bellman-Ford-type algorithms compete? | Only on networks of small depth. SPFA with the small-label-first rule beats Dijkstra with any comparison-based heap on random, scale-free, geometric and Internet topologies, and is 3-13 times slower on roads. |
| How much does preprocessing help point-to-point queries? | On road networks contraction hierarchies answer random queries 760 to 10,000 times faster than Dijkstra, ALT 14-20 times. On random, scale-free and Internet topologies our contraction hierarchy could not be built within its time limit; ALT still gives about a factor of ten there. |
| What happens when a link fails? | The expected number of labels to recompute equals the mean depth of the shortest path tree (proved, and confirmed exactly): 8 to 978 vertices, under 0.2% of every network. Over 3,000 failures per network the mean repair was 470 to 110,000 times faster than recomputation; the worst case costs as much as a recomputation. |

The structure of the network decides which algorithm wins. All numbers come from
`results/summary.json`, which is generated from the raw records in `results/raw/`.

## Repository map

| Path | Content |
|---|---|
| `thesis/output/Thesis.pdf` | The thesis (also `.docx` and `.tex`) |
| `web/index.html` | Interactive site: live algorithms on the Astana street network, results, sources. Open the file in a browser. |
| `src/` | C++17 framework: `graph.hpp`, `heaps.hpp`, `sssp.hpp`, `p2p.hpp`, `dynamic.hpp`, driver `main.cpp` |
| `experiments/` | `run_all.py` (experiment plan), `analyze.py` (tables, figures, summary), `make_diagrams.py` |
| `results/` | Raw measurements (`raw/`), tables (`tables/`), figures (`figures/`), `summary.json` |
| `literature/` | Annotated bibliography of about 180 sources in three parts, and the university's thesis requirements |
| `thesis/` | Source of the thesis text (`content_*.py`), reference database (`refs.py`), build scripts |
| `data/dimacs/` | Road networks of the 9th DIMACS Implementation Challenge (compressed) |
| `data/snap/` | Measured Internet topologies from the Stanford Large Network Dataset Collection (compressed) |

## Algorithms

- **Single source:** Dijkstra with binary, 4-ary, 8-ary, pairing, lazy binary and radix heaps; Dial's buckets;
  Bellman-Ford; SPFA; SPFA with the small-label-first rule.
- **Point to point:** Dijkstra with early termination, bidirectional Dijkstra, A* with a Euclidean bound, ALT
  (landmarks and the triangle inequality), contraction hierarchies with stall-on-demand.
- **Dynamic:** incremental repair of the shortest path tree after a link failure, recovery or cost change, with
  proofs of correctness for cost increases and decreases (Theorems 2.1 and 2.2) and an exact expression for the
  expected size of the repaired region (Proposition 2.3).

## Networks

Four road networks of the 9th DIMACS Implementation Challenge (New York, San Francisco Bay Area, Colorado, Florida;
up to 1.07 million vertices, with distance and travel-time weights) and four synthetic models with about one
million vertices: grid, random G(n, m), scale-free (Barabási-Albert) and random geometric. Two measured Internet
topologies: as-Skitter (1.69 million routers, 11.1 million links) and the CAIDA autonomous-system graph of
November 2007 (26,475 vertices); their link costs are random.

## Verification

- `spbench test` cross-checks all implementations on random networks, including networks with zero-weight links:
  24,960 comparisons, zero failures.
- Every measured record carries a flag saying whether the result agrees with the reference algorithm. The number
  of disagreements in all experiments is zero.
- The JavaScript port used by the site is checked against Dijkstra on 400 random queries and against recomputation
  after 300 random link closures every time the map data is built.

## Reproduce

Requirements: a C++17 compiler, Python 3 with `matplotlib` and `python-docx`, and Node.js for the site data.

```
python experiments/unpack_data.py                                   # unpack the road networks
g++ -std=c++17 -O3 -march=native -o bin/spbench src/main.cpp        # compile
bin/spbench test                                                    # must print "0 failures"
python experiments/run_all.py                                       # all experiments, about 3 hours
python experiments/analyze.py                                       # tables, figures, summary.json
python experiments/make_diagrams.py
python thesis/build.py                                              # thesis (.docx, .tex)
node web/tools/build_data.js                                        # data for the site
```

`run_all.py` pins every run to one processor core (see `PIN` at the top of the script); on a machine with
performance and efficiency cores, unpinned timings varied by a factor of two. Timings depend on the machine;
operation counts and all computed distances do not.

## Limits

- Timings come from one laptop (Intel Core i5-12500H); repeated runs differed by up to about 30%, so differences
  of a few per cent between algorithms are not significant. Operation counts and distances are exact.
- The measured Internet topologies carry random link costs, and all networks are far larger than one routing area.
- The contraction hierarchy is not tuned; its failure outside road networks shows a lack of robustness of this
  implementation, not impossibility.
- Link costs are symmetric, the dynamic tree keeps one parent per vertex (no equal-cost multipath), and only
  single-link events are studied.
- The repair algorithm is compared with recomputation only, not with other dynamic algorithms.

## Data credits

Road benchmarks: 9th DIMACS Implementation Challenge (Demetrescu, Goldberg, Johnson, 2009). The files were taken
from the Internet Archive copy of the official challenge site. Internet topologies: Stanford Large Network Dataset
Collection (snap.stanford.edu/data). Street network of Astana: © OpenStreetMap
contributors, Open Database License. Fonts of the site: Overpass, Overpass Mono, Source Serif 4 (SIL Open Font
License).
