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
| Which priority queue is best for Dijkstra? | It depends on the network. On road networks a plain binary heap is as fast as any other queue; on small-world networks a radix heap is 2.8 times faster. |
| Can Bellman-Ford-type algorithms compete? | Only on networks of small depth. SPFA with the small-label-first rule beats Dijkstra with any comparison-based heap on random, scale-free and geometric networks, and is 3–13 times slower on roads. |
| How much does preprocessing help point-to-point queries? | On road networks contraction hierarchies answer random queries 720 to 10,000 times faster than Dijkstra, ALT 9–20 times. On random and scale-free networks the preprocessing of contraction hierarchies becomes impractical. |
| What happens when a link fails? | Repairing the shortest path tree is on average 660 to 94,000 times faster than recomputing it, because only the subtree below the failed link is recomputed. The worst case remains as expensive as a recomputation. |

The main lesson: the structure of the network matters more than its size. All numbers come from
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

## Algorithms

- **Single source:** Dijkstra with binary, 4-ary, 8-ary, pairing, lazy binary and radix heaps; Dial's buckets;
  Bellman-Ford; SPFA; SPFA with the small-label-first rule.
- **Point to point:** Dijkstra with early termination, bidirectional Dijkstra, A* with a Euclidean bound, ALT
  (landmarks and the triangle inequality), contraction hierarchies with stall-on-demand.
- **Dynamic:** incremental repair of the shortest path tree after a link failure, recovery or cost change, with a
  proof of correctness (Theorem 2.1 in the thesis).

## Networks

Four road networks of the 9th DIMACS Implementation Challenge (New York, San Francisco Bay Area, Colorado, Florida;
up to 1.07 million vertices, with distance and travel-time weights) and four synthetic models with about one
million vertices: grid, random G(n, m), scale-free (Barabási-Albert) and random geometric.

## Verification

- `spbench test` cross-checks all implementations on random networks: 20,900 comparisons, zero failures.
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
python experiments/run_all.py                                       # all experiments, about 2 hours
python experiments/analyze.py                                       # tables, figures, summary.json
python experiments/make_diagrams.py
python thesis/build.py                                              # thesis (.docx, .tex)
node web/tools/build_data.js                                        # data for the site
```

`run_all.py` pins every run to one processor core (see `PIN` at the top of the script); on a machine with
performance and efficiency cores, unpinned timings varied by a factor of two. Timings depend on the machine;
operation counts and all computed distances do not.

## Limits

- Timings come from one laptop (Intel Core i5-12500H).
- Communication networks are represented by synthetic models, not by measured ISP topologies.
- ALT and contraction hierarchies are implemented for undirected networks and return distances.
- The dynamic experiments cover single-link events, not batches.

## Data credits

Road benchmarks: 9th DIMACS Implementation Challenge (Demetrescu, Goldberg, Johnson, 2009). The files were taken
from the Internet Archive copy of the official challenge site. Street network of Astana: © OpenStreetMap
contributors, Open Database License. Fonts of the site: Overpass, Overpass Mono, Source Serif 4 (SIL Open Font
License).
