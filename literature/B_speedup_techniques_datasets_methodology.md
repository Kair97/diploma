# Literature base B: Speedup techniques / route planning in large networks; experimental methodology and datasets

Thesis: "Development and analysis of algorithms for finding shortest paths in network systems"
Compiled: 2026-12-07

## How to read this file

- Bibliographic data (authors, title, venue, volume/issue/pages, year, DOI) were checked in this session against Crossref and/or OpenAlex metadata records, DBLP records surfaced by web search, arXiv listing pages, or the official dataset pages. Anything not confirmed is explicitly tagged **(unverified)**.
- LNCS volume numbers are tagged **(LNCS no. unverified)** where the metadata record returned only "Lecture Notes in Computer Science" without the number; the number given is from memory and should be checked on the Springer page before final citation.
- "Abstract:" in a summary means the figure/claim was read from the paper's own abstract in this session. "Survey Table 1:" means the figure comes from Table 1 of Bast et al. (source 1; arXiv:1504.05140 version), which re-benchmarks the techniques on one machine. Statements tagged **(recalled, not re-verified)** come from general knowledge of the paper and were not re-read here.
- Reference benchmark used for most numbers below (Survey Table 1, source 1): Western Europe road network (PTV), 18.0 M vertices, 42.5 M directed arcs, travel-time metric, single core of an Intel X5680 3.33 GHz.

| Algorithm | Space (GiB) | Preprocessing (h:m) | Scanned vertices | Query time (µs) | Speedup vs Dijkstra (derived) |
|---|---|---|---|---|---|
| Dijkstra | 0.4 | – | 9,326,696 | 2,195,080 | 1 |
| Bidirectional Dijkstra | 0.4 | – | 4,914,804 | 1,205,660 | ~1.8 |
| CRP | 0.9 | 1:00 | 2,766 | 1,650 | ~1,330 |
| Arc Flags | 0.6 | 0:20 | 2,646 | 408 | ~5,400 |
| CH | 0.4 | 0:05 | 280 | 110 | ~20,000 |
| CHASE (CH + arc flags) | 0.6 | 0:30 | 28 | 5.76 | ~381,000 |
| HLC (compressed hub labels) | 1.8 | 0:50 | – | 2.55 | ~861,000 |
| TNR | 2.5 | 0:22 | – | 2.09 | ~1.05 M |
| TNR + AF | 5.4 | 1:24 | – | 0.70 | ~3.1 M |
| HL | 18.8 | 0:37 | – | 0.56 | ~3.9 M |
| HL-∞ | 17.7 | 60:00 | – | 0.25 | ~8.8 M |
| Table lookup | 1,208,358.7 | 145:30 | – | 0.06 | ~36.6 M |

(The "speedup" column is my arithmetic from the query-time column, not a figure printed in the survey. ALT, Reach/REAL, HH and SHARC are not rows in this table.)

---

## 1. Surveys and experimental comparisons

1. **Bast, H.; Delling, D.; Goldberg, A.; Müller-Hannemann, M.; Pajor, T.; Sanders, P.; Wagner, D.; Werneck, R. F.** "Route Planning in Transportation Networks." In: Kliemann, L., Sanders, P. (eds.) *Algorithm Engineering: Selected Results and Surveys*, LNCS 9220, Springer, 2016, pp. 19–80. DOI: 10.1007/978-3-319-49487-6_2. Preprint: arXiv:1504.05140 (updated version of MSR-TR-2014-4).
   Summary: The standard survey of the field; covers road-network techniques (goal-directed, separator-based, hierarchical, bounded-hop/labeling, combinations) plus public-transit and multimodal journey planning. Its Table 1 (reproduced above) shows the whole trade-off space on Western Europe: Dijkstra 2.2 s per query versus CH 110 µs with 5 min preprocessing, TNR 2.09 µs, HL 0.56 µs at 18.8 GiB. Best single source for comparative numbers in a thesis.

2. **Delling, D.; Sanders, P.; Schultes, D.; Wagner, D.** "Engineering Route Planning Algorithms." In: Lerner, J., Wagner, D., Zweig, K. A. (eds.) *Algorithmics of Large and Complex Networks*, LNCS 5515 (LNCS no. unverified), Springer, 2009, pp. 117–139. DOI: 10.1007/978-3-642-02094-0_7.
   Summary: Earlier overview of the "algorithm engineering" wave of 2005–2008 (highway hierarchies, highway-node routing, CH, transit nodes, ALT, arc flags, SHARC and combinations). Documents the progression from speedups of a few thousand to more than a million over Dijkstra on continental road networks (recalled, not re-verified), and discusses dynamic and time-dependent extensions.

3. **Sommer, C.** "Shortest-path queries in static networks." *ACM Computing Surveys* 46(4), 2014, pp. 1–31 (article no. unverified). DOI: 10.1145/2530531.
   Summary: Abstract: reviews point-to-point (approximate) shortest-path query methods across communities (algorithm engineering/route planning, databases, theory: distance oracles, spanners, labeling schemes), with the main focus on the trade-off between index size and query time. Covers general graphs and restricted classes (planar graphs, complex networks). Useful for the theoretical framing of the preprocessing/space/query trade-off.

4. **Madkour, A.; Aref, W. G.; Rehman, F. U.; Rahman, M. A.; Basalamah, S.** "A Survey of Shortest-Path Algorithms." arXiv:1705.02044 [cs.DS], 2017 (preprint; DBLP: CoRR abs/1705.02044). URL: https://arxiv.org/abs/1705.02044.
   Summary: Taxonomy-driven survey: static vs. dynamic graphs, exact vs. approximate, SSSP vs. APSP, goal-directed, hierarchical, time-dependent, stochastic and other variants. Qualitative (no unified benchmark); useful as a classification scheme for a thesis literature chapter. Not peer-reviewed (arXiv only).

5. **Wu, L.; Xiao, X.; Deng, D.; Cong, G.; Zhu, A. D.; Zhou, S.** "Shortest Path and Distance Queries on Road Networks: An Experimental Evaluation." *Proceedings of the VLDB Endowment* 5(5), 2012, pp. 406–417. DOI: 10.14778/2140436.2140438. Preprint: arXiv:1201.6564.
   Summary: Abstract: first systematic comparison, under one framework, of spatial-coherence-based and vertex-importance-based techniques on real road networks with up to 20 million vertices, measuring preprocessing time, space and query time for both path and distance queries. Motivated by earlier evaluations using only small graphs (≤100k vertices), distance-only queries, or a faulty implementation. The paper's experiments use the DIMACS USA graphs (recalled, not re-verified) and it is a good methodological template.

6. **Li, Y.; U, L. H.; Yiu, M. L.; Kou, N. M.** "An Experimental Study on Hub Labeling based Shortest Path Algorithms." *Proceedings of the VLDB Endowment* 11(4), 2017, pp. 445–457. DOI: 10.1145/3186728.3164141.
   Summary: Abstract: comprehensive experimental study of hub-labeling techniques, which are reported as 1–3 orders of magnitude faster in query time than alternatives at the cost of several-times-larger storage, enabling up to hundreds of thousands of queries per second. Proposes Significant-path-based Hub Pushing (SHP), which greatly reduces indexing time, and compares HL against other shortest-path solutions.

7. **Anirban, S.; Wang, J.; Islam, M. S.** "Experimental Evaluation of Indexing Techniques for Shortest Distance Queries on Road Networks." *2023 IEEE 39th International Conference on Data Engineering (ICDE)*, 2023, pp. 624–636. DOI: 10.1109/ICDE55515.2023.00054.
   Summary: Abstract: up-to-date experimental re-evaluation of state-of-the-art road-network distance indexes developed since the last formal evaluation (source 5); confirms some previously published results, questions others, and evaluates a simple path-compression technique. Gives recommendations on which index suits which application scenario.

8. **Bläsius, T.; Buchhold, V.; Wagner, D.; Zeitz, T.; Zündorf, M.** "Customizable Contraction Hierarchies – A Survey." arXiv:2502.10519 [cs.DS], submitted 14 Feb 2025 (preprint; journal publication status unverified). URL: https://arxiv.org/abs/2502.10519.
   Summary: Abstract: lays out the technical fundamentals of a well-tuned CCH implementation, reviews and combines recent advances, proposes further refinements, and reports an extensive evaluation showing CCH to be competitive in performance with both CH and CRP. The most recent (2025) survey-style treatment of metric-independent hierarchical routing.

---

## 2. Goal-directed techniques (ALT, reach, arc flags, geometric containers)

9. **Goldberg, A. V.; Harrelson, C.** "Computing the Shortest Path: A* Search Meets Graph Theory." *Proceedings of the Sixteenth Annual ACM-SIAM Symposium on Discrete Algorithms (SODA 2005)*, SIAM, 2005, pp. 156–165. Stable URL (DBLP): https://dblp.org/rec/conf/soda/GoldbergH05. DOI: unverified (not quoted). Tech report: MSR-TR-2004-24.
   Summary: Introduces ALT (A*, Landmarks, Triangle inequality): a small set of landmarks with precomputed distances yields admissible lower bounds for A* on arbitrary directed graphs using linear extra space; also new bidirectional A* variants. Abstract: the best variant outperforms previous algorithms, in particular A* with Euclidean bounds, "by a wide margin" on road networks (the abstract gives no numeric speedup).

10. **Goldberg, A. V.; Werneck, R. F.** "Computing Point-to-Point Shortest Paths from External Memory." *Proceedings of the 7th Workshop on Algorithm Engineering and Experiments (ALENEX 2005)*, SIAM, 2005, pp. 26–40. Stable URL (DBLP): https://dblp.org/rec/conf/alenex/GoldbergW05. DOI: unverified.
   Summary: Improves ALT and its preprocessing (landmark selection strategies) and gives a memory-efficient implementation that runs on a Pocket PC, keeping graph data on a flash card and in RAM only the part of the graph visited by the current query. Handles a North America road network with almost 30 million vertices.

11. **Gutman, R. J.** "Reach-Based Routing: A New Approach to Shortest Path Algorithms Optimized for Road Networks." *Proceedings of the Sixth Workshop on Algorithm Engineering and Experiments (ALENEX 2004)*, SIAM, 2004, pp. 100–111. Stable URL: https://researchr.org/publication/Gutman04. DOI: unverified.
   Summary: Defines the *reach* of a vertex (large if the vertex lies near the middle of some long shortest path) and prunes Dijkstra/A* using upper bounds on reach together with lower bounds on distances (Euclidean in the original paper). Full text was not accessed in this session, so no numeric results are quoted; the description follows later papers (sources 12, 1).

12. **Goldberg, A. V.; Kaplan, H.; Werneck, R. F.** "Reach for A*: Efficient Point-to-Point Shortest Path Algorithms." *Proceedings of the Eighth Workshop on Algorithm Engineering and Experiments (ALENEX 2006)*, SIAM, 2006, pp. 129–143. DOI: 10.1137/1.9781611972863.13. Extended version: "Reach for A*: Shortest Path Algorithms with Preprocessing," in *The Shortest Path Problem: Ninth DIMACS Implementation Challenge*, DIMACS Series vol. 74, AMS, 2009, pp. 93–139, DOI: 10.1090/dimacs/074/05.
   Summary: Abstract: improves Gutman's reach approach with a bidirectional version using implicit lower bounds and with shortcut arcs that reduce vertex reaches, greatly improving both preprocessing and query time; the result (RE) is as fast as highway hierarchies, simpler, and combines naturally with A* (REAL = reach + ALT) for significantly better query times.

13. **Lauther, U.** "An Extremely Fast, Exact Algorithm for Finding Shortest Paths in Static Networks with Geographical Background." In: *Geoinformation und Mobilität – von der Forschung zur praktischen Anwendung*, IfGI prints vol. 22 (volume number unverified), Münster, 2004, pp. 219–230. No DOI found.
   Summary: Origin of *arc flags*: the graph is partitioned into regions and each arc stores one bit per region indicating whether it lies on a shortest path into that region; queries relax only arcs flagged for the target region. Title, venue and pages confirmed only via secondary reference lists (arXiv:1705.02044 and others); primary text not accessed.

14. **Köhler, E.; Möhring, R. H.; Schilling, H.** "Acceleration of Shortest Path and Constrained Shortest Path Computation." In: *Experimental and Efficient Algorithms (WEA 2005)*, LNCS 3503 (LNCS no. unverified), Springer, 2005, pp. 126–138. DOI: 10.1007/11427186_13.
   Summary: Develops the arc-flag idea with different partitioning strategies and applies it to both ordinary and resource-constrained shortest paths. Reports speedups of several hundred over plain Dijkstra on large road networks (recalled, not re-verified; abstract not available in the metadata checked).

15. **Hilger, M.; Köhler, E.; Möhring, R. H.; Schilling, H.** "Fast Point-to-Point Shortest Path Computations with Arc-Flags." In: Demetrescu, C., Goldberg, A. V., Johnson, D. S. (eds.) *The Shortest Path Problem: Ninth DIMACS Implementation Challenge*, DIMACS Series in Discrete Mathematics and Theoretical Computer Science vol. 74, AMS, 2009, pp. 41–72. DOI: 10.1090/dimacs/074/03.
   Summary: The definitive arc-flags paper: efficient preprocessing via centralized shortest-path trees from region boundary nodes, bidirectional arc flags, and partition studies on the DIMACS road graphs. For context, Survey Table 1 gives arc flags on Western Europe at 0.6 GiB, 20 min preprocessing, 408 µs per query (~5,400× Dijkstra).

16. **Wagner, D.; Willhalm, T.; Zaroliagis, C.** "Geometric Containers for Efficient Shortest-Path Computation." *ACM Journal of Experimental Algorithmics* 10, 2005 (article no. unverified). DOI: 10.1145/1064546.1103378.
   Summary: Abstract: each edge stores a geometric object (container, e.g., bounding box) enclosing all targets reachable via a shortest path starting with that edge, giving linear-size preprocessing data and a significantly reduced Dijkstra search space on real traffic networks. Also treats the dynamic case, where updating containers is two to three times faster than recomputing from scratch.

17. **Bauer, R.; Delling, D.** "SHARC: Fast and Robust Unidirectional Routing." *ACM Journal of Experimental Algorithmics* 14, 2009 (article no. unverified). DOI: 10.1145/1498698.1537599. Conference version: ALENEX 2008, SIAM, pp. 13–26, DOI: 10.1137/1.9781611972887.2.
   Summary: Abstract: combines shortcuts (contraction) with multi-level arc flags into a *unidirectional* technique that competes with bidirectional approaches, which matters for scenarios where backward search is prohibited (timetable information, time-dependent networks).

18. **Bauer, R.; Delling, D.; Sanders, P.; Schieferdecker, D.; Schultes, D.; Wagner, D.** "Combining Hierarchical and Goal-Directed Speed-Up Techniques for Dijkstra's Algorithm." *ACM Journal of Experimental Algorithmics* 15, 2010 (article no. unverified). DOI: 10.1145/1671970.1671976. Conference version: WEA 2008, LNCS, pp. 303–318, DOI: 10.1007/978-3-540-68552-4_23.
   Summary: Abstract: systematic study of combinations (e.g., CH + arc flags = CHASE, transit nodes + arc flags, core-ALT), which give the best results in many scenarios including unit-disk graphs, grids and time-expanded timetables. Survey Table 1: CHASE answers Western Europe queries in 5.76 µs scanning 28 vertices; TNR+AF in 0.70 µs.

---

## 3. Hierarchical, separator-based and labeling techniques

19. **Sanders, P.; Schultes, D.** "Highway Hierarchies Hasten Exact Shortest Path Queries." In: *Algorithms – ESA 2005*, LNCS 3669 (LNCS no. unverified), Springer, 2005, pp. 568–579. DOI: 10.1007/11561071_51.
   Summary: Introduces highway hierarchies: levels of "highway" edges are identified by local searches and the graph is contracted level by level. Abstract (as quoted by search result): preprocesses USA / Western Europe road networks (eight-digit node counts) "in a few hours using linear space"; exact queries take about 8 ms, about 2,000 times faster than Dijkstra.

20. **Sanders, P.; Schultes, D.** "Engineering Highway Hierarchies." *ACM Journal of Experimental Algorithmics* 17, 2012 (article no. unverified). DOI: 10.1145/2133803.2330080. Conference version: ESA 2006, LNCS, DOI: 10.1007/11841036_71.
   Summary: Journal version of the ESA 2005/2006 papers with proofs and additional experiments; adds node contraction, distance tables at the top level and faster preprocessing, bringing preprocessing to minutes and queries to about a millisecond or below on continental networks (figures recalled, not re-verified).

21. **Geisberger, R.; Sanders, P.; Schultes, D.; Delling, D.** "Contraction Hierarchies: Faster and Simpler Hierarchical Routing in Road Networks." In: *Experimental Algorithms (WEA 2008)*, LNCS 5038 (LNCS no. unverified), Springer, 2008, pp. 319–333. DOI: 10.1007/978-3-540-68552-4_24.
   Summary: Nodes are ordered by "importance" and contracted one by one, adding shortcuts that preserve distances; a query is a bidirectional Dijkstra that only goes "upward." Abstract (partially confirmed by search snippet): about five times lower query times than the best previous hierarchical Dijkstra-based technique. Survey Table 1: 0.4 GiB, 5 min preprocessing, 280 scanned vertices, 110 µs per query on Western Europe (~20,000× Dijkstra).

22. **Geisberger, R.; Sanders, P.; Schultes, D.; Vetter, C.** "Exact Routing in Large Road Networks Using Contraction Hierarchies." *Transportation Science* 46(3), 2012, pp. 388–404. DOI: 10.1287/trsc.1110.0401.
   Summary: Journal version of CH. Abstract: handles road networks of whole continents; a query finds an exact shortest path "in a fraction of a millisecond, visiting only a few hundred nodes"; includes a mobile-device implementation that handles traffic changes and a CH-based many-to-many distance-table algorithm that was the fastest at the time.

23. **Bast, H.; Funke, S.; Sanders, P.; Schultes, D.** "Fast Routing in Road Networks with Transit Nodes." *Science* 316(5824), 2007, p. 566. DOI: 10.1126/science.1137521.
   Summary: Abstract: long-distance trips leave any location through one of a few important junctions (transit nodes), so queries reduce to a few table lookups. On Western Europe and USA maps the best query times improved on the previous best published figures by two orders of magnitude and are "more than one million times faster than the best known algorithm for general networks."

24. **Bast, H.; Funke, S.; Matijevic, D.; Sanders, P.; Schultes, D.** "In Transit to Constant Time Shortest-Path Queries in Road Networks." *Proceedings of the Ninth Workshop on Algorithm Engineering and Experiments (ALENEX 2007)*, SIAM, 2007, pp. 46–59. DOI: 10.1137/1.9781611972870.5.
   Summary: Full technical paper on transit node routing with two implementations (grid-based and highway-hierarchy-based). Abstract: on the US road map, trade-offs between average query time 5–63 µs, preprocessing time 59–1200 min and storage overhead 21–244 bytes/node.

25. **Delling, D.; Goldberg, A. V.; Pajor, T.; Werneck, R. F.** "Customizable Route Planning." In: *Experimental Algorithms (SEA 2011)*, LNCS 6630 (LNCS no. unverified), Springer, 2011, pp. 376–387. DOI: 10.1007/978-3-642-20662-7_32.
   Summary: Introduces CRP: a multilevel overlay over a balanced graph partition, splitting preprocessing into a slow metric-independent phase and a fast metric-dependent "customization" phase, so that new cost functions can be introduced quickly. Survey Table 1: 0.9 GiB, 1 h (metric-independent) preprocessing, 1,650 µs per query on Western Europe.

26. **Delling, D.; Goldberg, A. V.; Pajor, T.; Werneck, R. F.** "Customizable Route Planning in Road Networks." *Transportation Science* 51(2), 2017, pp. 566–591 (published online 2015). DOI: 10.1287/trsc.2014.0579.
   Summary: Abstract: first routing engine satisfying all requirements of a production system: arbitrary metrics and turn costs, real-time queries, and incorporation of a new metric in less than a second (fast enough for real-time traffic and personalized cost functions); metric-specific data is a small fraction of the graph. Core of the Bing Maps routing engine.

27. **Dibbelt, J.; Strasser, B.; Wagner, D.** "Customizable Contraction Hierarchies." *ACM Journal of Experimental Algorithmics* 21(1), Article 1.5, 2016, pp. 1.5:1–1.5:49. DOI: 10.1145/2886843. Conference version: SEA 2014, LNCS 8504, pp. 271–282, DOI: 10.1007/978-3-319-07959-2_23. Preprint: arXiv:1402.0402.
   Summary: Abstract: extends CH to a three-phase workflow (metric-independent preprocessing on the unweighted topology using nested-dissection orders, lightweight customization to a specific weight, query). In-depth experiments on large road and game maps show CCH is very practical where edge weights change often.

28. **Cohen, E.; Halperin, E.; Kaplan, H.; Zwick, U.** "Reachability and Distance Queries via 2-Hop Labels." *SIAM Journal on Computing* 32(5), 2003, pp. 1338–1355. DOI: 10.1137/S0097539702403098. (Preliminary version: SODA 2002.)
   Summary: Abstract: introduces 2-hop covers/labels: each vertex gets a label so that a distance or reachability query on (u, v) is answered from the two labels alone; gives an algorithm for near-optimal 2-hop covers. Experiments show total label size is typically not much larger than the network itself and far smaller than an explicit transitive closure. Theoretical basis of all hub-labeling methods.

29. **Abraham, I.; Delling, D.; Goldberg, A. V.; Werneck, R. F.** "A Hub-Based Labeling Algorithm for Shortest Paths in Road Networks." In: *Experimental Algorithms (SEA 2011)*, LNCS 6630 (LNCS no. unverified), Springer, 2011, pp. 230–241. DOI: 10.1007/978-3-642-20662-7_20. Tech report: MSR-TR-2010-165.
   Summary: First practical implementation of the labeling algorithm that source 33 showed to have the best theoretical bounds; abstract: faster than the fastest method previously studied. Survey Table 1: HL answers Western Europe distance queries in 0.56 µs with 37 min preprocessing but 18.8 GiB of labels.

30. **Abraham, I.; Delling, D.; Goldberg, A. V.; Werneck, R. F.** "Hierarchical Hub Labelings for Shortest Paths." In: *Algorithms – ESA 2012*, LNCS 7501 (LNCS no. unverified), Springer, 2012, pp. 24–35. DOI: 10.1007/978-3-642-33090-2_4.
   Summary: Studies hub labelings that respect a vertex order (hierarchical labelings), gives improved label-construction algorithms and smaller labels, extending practical HL beyond road networks (recalled, not re-verified; abstract not in metadata). Survey Table 1 lists the optimized HL-∞ variant at 0.25 µs per query (60 h preprocessing) and compressed HLC at 2.55 µs with 1.8 GiB.

31. **Akiba, T.; Iwata, Y.; Yoshida, Y.** "Fast Exact Shortest-Path Distance Queries on Large Networks by Pruned Landmark Labeling." *Proceedings of the 2013 ACM SIGMOD International Conference on Management of Data*, ACM, 2013, pp. 349–360. DOI: 10.1145/2463676.2465315. Preprint: arXiv:1304.4661.
   Summary: Abstract: computes 2-hop distance labels by running a BFS from every vertex with pruning, plus bit-parallel BFS (32/64 simultaneous searches); handles social and web graphs with hundreds of millions of edges, about two orders of magnitude larger than previous exact methods, with comparable query time. Key reference for non-road (complex/communication) networks.

32. **Delling, D.; Goldberg, A. V.; Nowatzyk, A.; Werneck, R. F.** "PHAST: Hardware-Accelerated Shortest Path Trees." *Journal of Parallel and Distributed Computing* 73(7), 2013, pp. 940–952 (online 2012). DOI: 10.1016/j.jpdc.2012.02.007. Conference version: IEEE IPDPS 2011, pp. 921–931, DOI: 10.1109/IPDPS.2011.89.
   Summary: One-to-all shortest paths after CH preprocessing become essentially a linear sweep over all vertices, with good locality and multi-core/SSE parallelism. Abstract (MSR page): the GPU implementation is up to three orders of magnitude faster than Dijkstra on a high-end CPU, making all-pairs applications (diameter, exact arc flags, reaches, betweenness) practical on continental road networks.

33. **Abraham, I.; Fiat, A.; Goldberg, A. V.; Werneck, R. F.** "Highway Dimension, Shortest Paths, and Provably Efficient Algorithms." *Proceedings of the Twenty-First Annual ACM-SIAM Symposium on Discrete Algorithms (SODA 2010)*, SIAM, 2010, pp. 782–793. DOI: 10.1137/1.9781611973075.64. Journal version: Abraham, Delling, Fiat, Goldberg, Werneck, "Highway Dimension and Provably Efficient Shortest Path Algorithms," *Journal of the ACM* 63(5), 2016, pp. 1–26, DOI: 10.1145/2985473.
   Summary: Abstract: gives the first rigorous efficiency proofs for many practical heuristics (reach, CH, transit nodes, labeling) by introducing *highway dimension*; low highway dimension provides a unified explanation of why these methods work on road networks. Essential for the theoretical-analysis part of a thesis.

34. **Ouyang, D.; Qin, L.; Chang, L.; Lin, X.; Zhang, Y.; Zhu, Q.** "When Hierarchy Meets 2-Hop-Labeling: Efficient Shortest Distance Queries on Road Networks." *Proceedings of the 2018 International Conference on Management of Data (SIGMOD '18)*, ACM, 2018, pp. 709–724. DOI: 10.1145/3183713.3196913. Extended journal version: *The VLDB Journal* 32(6), 2023, pp. 1263–1287, DOI: 10.1007/s00778-023-00789-x.
   Summary: Abstract: proposes the H2H index (tree-decomposition-based hierarchical 2-hop labels) to avoid the large search space of hierarchy methods on long queries and the wasted work of hop-based methods on short queries; on large road networks including the whole USA it achieves an order-of-magnitude query speedup over the prior state of the art at comparable indexing time and size.

35. **Farhan, M.; Koehler, H.; Ohms, R.; Wang, Q.** "Hierarchical Cut Labelling – Scaling Up Distance Queries on Road Networks." *Proceedings of the ACM on Management of Data* 1(4) (SIGMOD), 2023, pp. 1–25. DOI: 10.1145/3626731.
   Summary: Abstract: categorizes labeling solutions into hub-based, highway-based and tree-decomposition labelings and proposes a labeling built on a balanced hierarchy of vertex cuts (HC2L) to reduce label size and query time. A reproducibility report (DOI: 10.1145/3687998.3717054) states the core claims are reproducible. Representative of 2023–2025 state of the art.

---

## 4. Dynamic and time-dependent shortest paths

36. **Ramalingam, G.; Reps, T.** "An Incremental Algorithm for a Generalization of the Shortest-Path Problem." *Journal of Algorithms* 21(2), 1996, pp. 267–305. DOI: 10.1006/jagm.1996.0046.
   Summary: Classic dynamic SSSP algorithm handling edge insertions, deletions and weight changes; its cost is bounded in terms of the size of the *change* in input and output (the "bounded incremental" model) rather than the graph size (recalled, not re-verified). Basis of most practical dynamic-SSSP codes and of LPA*/D* Lite-style replanning.

37. **Frigioni, D.; Marchetti-Spaccamela, A.; Nanni, U.** "Fully Dynamic Algorithms for Maintaining Shortest Paths Trees." *Journal of Algorithms* 34(2), 2000, pp. 251–281. DOI: 10.1006/jagm.1999.1048. (Related: same authors, "Fully dynamic shortest paths in digraphs with arbitrary arc weights," *Journal of Algorithms* 49(1), 2003, pp. 86–113, DOI: 10.1016/S0196-6774(03)00082-8.)
   Summary: Fully dynamic maintenance of a shortest-path tree under weight increases and decreases, with update bounds expressed in output-complexity terms (number of vertices whose distance changes) (recalled, not re-verified). Standard comparator, together with source 36, in experimental studies of dynamic SSSP.

38. **Demetrescu, C.; Italiano, G. F.** "A New Approach to Dynamic All Pairs Shortest Paths." *Journal of the ACM* 51(6), 2004, pp. 968–992. DOI: 10.1145/1039488.1039492.
   Summary: Abstract: fully dynamic APSP for general directed graphs with non-negative real weights supporting any sequence of updates in O(n² log³ n) amortized time per update and unit worst-case time per distance query; deterministic, uses simple data structures and "appears to be very fast in practice."

39. **Schultes, D.; Sanders, P.** "Dynamic Highway-Node Routing." In: *Experimental Algorithms (WEA 2007)*, LNCS 4525 (LNCS no. unverified), Springer, 2007, pp. 66–79. DOI: 10.1007/978-3-540-72845-0_6.
   Summary: Introduces highway-node routing (multi-level overlay graphs defined by node sets taken from highway hierarchies) designed so that edge-weight changes (e.g., traffic jams) can be handled by updating only the affected parts of the overlay or by a modified query. Direct predecessor of CH (recalled, not re-verified; abstract not in metadata).

40. **Batz, G. V.; Delling, D.; Sanders, P.; Vetter, C.** "Time-Dependent Contraction Hierarchies." *Proceedings of the Eleventh Workshop on Algorithm Engineering and Experiments (ALENEX 2009)*, SIAM, 2009, pp. 97–105. DOI: 10.1137/1.9781611972894.10.
   Summary: Abstract: generalizes CH to time-dependent edge weights (travel-time functions); the first hierarchical speedup technique for time-dependent routing allowing bidirectional queries. On large realistic networks with considerable time dependence (Germany, weekdays) it outperforms previous techniques in query time with comparable or lower preprocessing time.

41. **Batz, G. V.; Geisberger, R.; Sanders, P.; Vetter, C.** "Minimum Time-Dependent Travel Times with Contraction Hierarchies." *ACM Journal of Experimental Algorithmics* 18, 2013 (article no. unverified). DOI: 10.1145/2444016.2444020.
   Summary: Abstract: on the German road network, earliest-arrival queries in less than 1.5 ms; 24-hour travel-time profile queries in less than 40 ms (3.2 ms with about 1% allowed error); the TCH structures need less than 1 GiB and are built in about 30 minutes.

42. **Nannicini, G.; Delling, D.; Schultes, D.; Liberti, L.** "Bidirectional A* Search on Time-Dependent Road Networks." *Networks* 59(2), 2012, pp. 240–251 (online 2011). DOI: 10.1002/net.20438.
   Summary: Shows how to run bidirectional ALT when the arrival time (and thus the backward search start) is unknown, using a time-independent lower-bound graph for the backward search; evaluated on continental-size time-dependent road networks. Bibliographic data confirmed; abstract not read in this session.

43. **Ouyang, D.; Yuan, L.; Qin, L.; Chang, L.; Zhang, Y.; Lin, X.** "Efficient Shortest Path Index Maintenance on Dynamic Road Networks with Theoretical Guarantees." *Proceedings of the VLDB Endowment* 13(5), 2020, pp. 602–615. DOI: 10.14778/3377369.3377371.
   Summary: Abstract: maintains the CH shortcut index under edge-weight updates with a shortcut-centric paradigm (SS-Graph and shortcut weight propagation), for streaming and batch updates with non-trivial theoretical guarantees; reports 2–3 orders of magnitude speedup over the previous state of the art in the streaming-update scenario.

44. **Zhang, M.; Li, L.; Hua, W.; Mao, R.; Chao, P.; Zhou, X.** "Dynamic Hub Labeling for Road Networks." *2021 IEEE 37th International Conference on Data Engineering (ICDE)*, 2021, pp. 336–347. DOI: 10.1109/ICDE51399.2021.00036.
   Summary: Abstract: takes tree-decomposition-based hub labeling (H2H-style) as the underlying index and designs algorithms to maintain it incrementally when traffic conditions change edge weights, since a stale index gives incorrect answers. Representative of dynamic labeling for road networks.

45. **Zhang, M.; Li, L.; Zhou, X.** "An Experimental Evaluation and Guideline for Path Finding in Weighted Dynamic Network." *Proceedings of the VLDB Endowment* 14(11), 2021, pp. 2127–2140. DOI: 10.14778/3476249.3476267.
   Summary: Abstract: defines a complete problem space for the dynamic shortest path problem (topology, update pattern, query characteristics), re-implements state-of-the-art methods under one standard, tests them on synthetic dynamic networks, introduces "dynamic degree" and throughput as evaluation criteria, and validates on real dynamic networks. A methodological template for experimental chapters on dynamic networks.

46. **Ferone, D.; Festa, P.; Napoletano, A.; Pastore, T.** "Shortest Paths on Dynamic Graphs: A Survey." *Pesquisa Operacional* 37(3), 2017, pp. 487–508. DOI: 10.1590/0101-7438.2017.037.03.0487.
   Summary: Survey of dynamic shortest-path problems and reoptimization algorithms (incremental, decremental, fully dynamic SSSP and APSP). Bibliographic data confirmed via Crossref; contents not read in this session.

47. **Zhang, M.; Zhou, X.; Li, L.; Liu, Z.; Trajcevski, G.; Huang, Y.; Zhou, X.** "A Universal Scheme for Dynamic Partitioned Shortest Path Index: Survey, Improvement, and Experiments." arXiv:2310.08213 [cs.DB], v1 12 Oct 2023, v3 27 Feb 2025 (preprint; peer-reviewed venue unverified). URL: https://arxiv.org/abs/2310.08213.
   Summary: Abstract: surveys shortest-path algorithms and partition methods, proposes "no-boundary" and "post-boundary" strategies alongside the existing pre-boundary one, and a three-dimensional design scheme (SP algorithm × partition method × PSP strategy) from which five new partitioned indexes with better query or update efficiency are built and evaluated.

48. **Farhan, M.; Koehler, H.; Wang, Q.** "Dual-Hierarchy Labelling: Scaling Up Distance Queries on Dynamic Road Networks." *Proceedings of the ACM on Management of Data* 3(1) (SIGMOD), 2025, pp. 1–25. DOI: 10.1145/3709685.
   Summary: Recent (2025) dynamic distance-labelling index for road networks from the group behind source 35. Bibliographic data confirmed via Crossref; abstract/results not read in this session, so no numbers are quoted.

---

## 5. Learning-based and neural approaches

49. **Rizi, F. S.; Schlötterer, J.; Granitzer, M.** "Shortest Path Distance Approximation Using Deep Learning Techniques." *2018 IEEE/ACM International Conference on Advances in Social Networks Analysis and Mining (ASONAM)*, 2018, pp. 1007–1014. DOI: 10.1109/ASONAM.2018.8508763. Preprint: arXiv:2002.05257.
   Summary: Abstract: feeds node embeddings (learned by deep-learning embedding methods) into a feed-forward network to approximate shortest-path distances with relatively low distortion; evaluated on Facebook, BlogCatalog, YouTube and Flickr social graphs. Approximate, not exact.

50. **Qi, J.; Wang, W.; Zhang, R.; Zhao, Z.** "A Learning Based Approach to Predict Shortest-Path Distances." *Proceedings of the 23rd International Conference on Extending Database Technology (EDBT 2020)*, 2020, pp. 367–370. DOI: 10.5441/002/edbt.2020.34. (Note: the task brief listed the authors as "Qi et al."; the confirmed author list is as given here.)
   Summary: Proposes vdist2vec, which learns vertex embeddings jointly with an MLP that predicts distances on road networks, with variants vdist2vec-L (improved loss) and vdist2vec-S (improved structure); baselines include landmark methods and the approach of source 49. Short paper (4 pages).

51. **Huang, S.; Wang, Y.; Zhao, T.; Li, G.** "A Learning-based Method for Computing Shortest Path Distances on Road Networks." *2021 IEEE 37th International Conference on Data Engineering (ICDE)*, 2021, pp. 360–371. DOI: 10.1109/ICDE51399.2021.00038. Journal extension: Zhao, Huang, Wang, Chai, Li, "RNE: computing shortest paths using road network embedding," *The VLDB Journal* 31, 2022, pp. 507–528, DOI: 10.1007/s00778-021-00705-1 (journal details from a search summary).
   Summary: Abstract: hierarchical road-network embedding with an L1 metric approximates shortest-path distance in 60–150 nanoseconds with error ratio below 0.7% and scales to millions of nodes; includes a fine-tuning method for selecting training data. Approximate answers only.

52. **Veličković, P.; Ying, R.; Padovano, M.; Hadsell, R.; Blundell, C.** "Neural Execution of Graph Algorithms." *International Conference on Learning Representations (ICLR 2020)*, 2020. Stable URL: https://arxiv.org/abs/1910.10593.
   Summary: Abstract: trains GNN architectures to imitate individual steps of classical graph algorithms: parallel (BFS, Bellman-Ford) and sequential (Prim), i.e., learning in the space of algorithms rather than mapping inputs directly to outputs. Founding paper for neural algorithmic reasoning on shortest paths.

53. **Veličković, P.; Blundell, C.** "Neural algorithmic reasoning." *Patterns* 2(7), 2021, article 100273. DOI: 10.1016/j.patter.2021.100273.
   Summary: Abstract: position paper presenting neural algorithmic reasoning (building neural networks that execute algorithmic computation) and arguing for its potential to run classical algorithms on inputs previously inaccessible to them (raw, noisy real-world data). Conceptual; no benchmark numbers.

54. **Arfaee, S. J.; Zilles, S.; Holte, R. C.** "Learning heuristic functions for large state spaces." *Artificial Intelligence* 175(16–17), 2011, pp. 2075–2098. DOI: 10.1016/j.artint.2011.08.001.
   Summary: Bootstrap learning of heuristic functions for A*/IDA*-style search: a weak heuristic is iteratively improved by training on instances solved with the current heuristic. Established reference for learned A* heuristics (state-space search, not road networks). Bibliographic data confirmed; abstract not read in this session.

55. **Choudhary, G.; Zhou, L.; Rayhan, Y.; Aref, W. G.** "An Empirical Survey and Benchmark of Learned Distance Indexes for Road Networks." arXiv:2602.04068 [cs.LG], submitted 3 Feb 2026 (preprint under review; not peer-reviewed). URL: https://arxiv.org/abs/2602.04068.
   Summary: Benchmarks ten ML-based distance estimators against classical baselines (three approximate indexes and one state-of-the-art exact index) on seven real road networks with trajectory-derived workloads, measuring approximation error, preprocessing time, query latency and storage; proposes a unified encoder–decoder abstraction. Most recent overview of learned approaches; cite as a preprint.

---

## 6. Datasets, graph generators and experimental methodology

56. **Demetrescu, C.; Goldberg, A. V.; Johnson, D. S. (eds.)** *The Shortest Path Problem: Ninth DIMACS Implementation Challenge.* DIMACS Series in Discrete Mathematics and Theoretical Computer Science, vol. 74. American Mathematical Society, 2009. ISBN 978-0-8218-4383-3 (print), 978-1-4704-1778-9 (online). DOI: 10.1090/dimacs/074.
   Official benchmark page: http://www.diag.uniroma1.it/challenge9/download.shtml (formerly www.dis.uniroma1.it/~challenge9). Workshop held at DIMACS, Rutgers, 13–14 November 2006.
   Summary: Proceedings of the challenge that created the standard reproducible benchmark for shortest-path codes: generators, real-world inputs, reference solvers and reporting scripts (package ch9-1.1.tar.gz). The 12 USA road graphs below are the de facto standard test set; each comes in a physical-distance and a travel-time version with a shared coordinate file. The official page warns that the data "has numerous errors, in particular gaps in major highways and bridges."

   USA road networks (exact counts from the official download page):

   | Name | Description | # nodes | # arcs |
   |---|---|---|---|
   | USA | Full USA | 23,947,347 | 58,333,344 |
   | CTR | Central USA | 14,081,816 | 34,292,496 |
   | W | Western USA | 6,262,104 | 15,248,146 |
   | E | Eastern USA | 3,598,623 | 8,778,114 |
   | LKS | Great Lakes | 2,758,119 | 6,885,658 |
   | CAL | California and Nevada | 1,890,815 | 4,657,742 |
   | NE | Northeast USA | 1,524,453 | 3,897,636 |
   | NW | Northwest USA | 1,207,945 | 2,840,208 |
   | FLA | Florida | 1,070,376 | 2,712,798 |
   | COL | Colorado | 435,666 | 1,057,066 |
   | BAY | San Francisco Bay Area | 321,270 | 800,172 |
   | NY | New York City | 264,346 | 733,846 |

   File naming on the official page (relative to http://www.diag.uniroma1.it/challenge9/): `data/USA-road-d/USA-road-d.NY.gr.gz` (distance), `data/USA-road-t/USA-road-t.NY.gr.gz` (travel time), `data/USA-road-d/USA-road-d.NY.co.gz` (coordinates); replace NY with the instance name. The same page also lists a small contributed instance, Rome99 (3,353 vertices, 8,870 edges).
   Verification note: on 2026-12-07 the live host refused connections from this environment; the table was read from the Internet Archive copy of the official page (snapshot 2023-12-27, https://web.archive.org/web/20231227004224/http://www.diag.uniroma1.it/challenge9/download.shtml). The USA, CTR, W and NE rows were additionally confirmed by a web-search snippet of the live page.

57. **Leskovec, J.; Krevl, A.** "SNAP Datasets: Stanford Large Network Dataset Collection." June 2014. URL: http://snap.stanford.edu/data (the citation form requested by the SNAP page itself, @misc key `snapnets`).
   Summary: Curated collection of real graphs (social, web, communication, Internet AS/peer-to-peer topologies, road networks). Road graphs as listed on the SNAP index page: roadNet-CA 1,965,206 nodes / 2,766,607 edges; roadNet-PA 1,088,092 / 1,541,898; roadNet-TX 1,379,917 / 1,921,660 (undirected, unweighted, so weights must be synthesized for weighted shortest-path experiments).

58. **Knight, S.; Nguyen, H. X.; Falkner, N.; Bowden, R.; Roughan, M.** "The Internet Topology Zoo." *IEEE Journal on Selected Areas in Communications* 29(9), 2011, pp. 1765–1775. DOI: 10.1109/JSAC.2011.111002. Dataset site: http://www.topology-zoo.org/ (URL not re-checked in this session).
   Summary: Abstract: a store of network topologies transcribed from maps that network operators publish themselves, described as the most accurate large-scale collection of network topologies available. Graphs are small (tens to hundreds of nodes), which suits correctness tests and small-scale routing experiments for communication networks; number of networks in the collection not verified here.

59. **Haklay, M.; Weber, P.** "OpenStreetMap: User-Generated Street Maps." *IEEE Pervasive Computing* 7(4), 2008, pp. 12–18. DOI: 10.1109/MPRV.2008.80. Data: https://www.openstreetmap.org (extracts commonly taken from https://download.geofabrik.de; these URLs not re-checked in this session).
   Summary: The standard citable description of the OpenStreetMap project and its volunteered-geographic-information model. OSM is the main open source of current, routable road graphs of arbitrary regions (ODbL licence), used by open routing engines; graph sizes depend on the extract and the extraction rules, so they must be reported per experiment.

60. **Spring, N.; Mahajan, R.; Wetherall, D.** "Measuring ISP Topologies with Rocketfuel." *Proceedings of ACM SIGCOMM 2002*, pp. 133–145. DOI: 10.1145/633025.633039 (also *ACM SIGCOMM Computer Communication Review* 32(4), DOI: 10.1145/964725.633039). Journal version: Spring, Mahajan, Wetherall, Anderson, *IEEE/ACM Transactions on Networking* 12(1), 2004, pp. 2–16, DOI: 10.1109/TNET.2003.822655.
   Summary: Abstract: new Internet mapping techniques for directly measuring router-level ISP topologies, reducing the number of required traceroutes by three orders of magnitude versus brute-force all-to-all probing without significant loss of accuracy. The resulting router-level ISP maps (with inferred link weights in follow-up work) are a classic test set for routing in communication networks.

61. **Luckie, M.; Huffaker, B.; Dhamdhere, A.; Giotsas, V.; claffy, k.** "AS Relationships, Customer Cones, and Validation." *Proceedings of the 2013 ACM Internet Measurement Conference (IMC '13)*, 2013, pp. 243–256. DOI: 10.1145/2504730.2504735. Dataset: "The CAIDA AS Relationships Dataset, <date range used>", https://www.caida.org/catalog/datasets/as-relationships/.
   Summary: Abstract: an algorithm inferring AS business relationships from BGP paths without assuming valley-free paths. CAIDA's `serial-1` files are inferred from BGP data with a method similar to this paper; `serial-2` adds relationships from Ark traceroute data and multilateral peering. Gives an AS-level Internet graph for policy-aware or plain shortest-path experiments; CAIDA asks that the dataset be cited with the date range used.

62. **Erdős, P.; Rényi, A.** "On Random Graphs I." *Publicationes Mathematicae (Debrecen)* 6, 1959, pp. 290–297. No DOI confirmed.
   Summary: Introduces the uniform random graph model G(n, M) and studies connectivity thresholds. Citation basis for the "random graph" generator used as the unstructured baseline in synthetic experiments.

63. **Erdős, P.; Rényi, A.** "On the Evolution of Random Graphs." *Publications of the Mathematical Institute of the Hungarian Academy of Sciences (Magyar Tud. Akad. Mat. Kutató Int. Közl.)*, Series A, 5, 1960, pp. 17–61. No DOI confirmed. (The Hungarian Academy repository real.mtak.hu catalogues the same paper as vol. 5(1–2), 1959; 1960 is the commonly cited year, also given by Zentralblatt.)
   Summary: Describes the evolution of random graphs as edges are added, including the emergence of the giant component. Cited together with source 62 for the Erdős–Rényi model.

64. **Barabási, A.-L.; Albert, R.** "Emergence of Scaling in Random Networks." *Science* 286(5439), 1999, pp. 509–512. DOI: 10.1126/science.286.5439.509.
   Summary: Abstract: many large networks have scale-free power-law degree distributions, explained by two mechanisms: growth and preferential attachment. The BA generator produces hub-dominated graphs (models of Internet/WWW-like topologies), on which hierarchy-based road speedups behave very differently than on road graphs.

65. **Watts, D. J.; Strogatz, S. H.** "Collective dynamics of 'small-world' networks." *Nature* 393(6684), 1998, pp. 440–442. DOI: 10.1038/30918.
   Summary: Introduces the small-world model: rewiring a regular ring lattice with probability p yields graphs with high clustering yet short average path length. Standard generator for studying how average shortest-path length depends on topology.

66. **Waxman, B. M.** "Routing of Multipoint Connections." *IEEE Journal on Selected Areas in Communications* 6(9), 1988, pp. 1617–1622. DOI: 10.1109/49.12889.
   Summary: Paper on multipoint (Steiner-tree) routing in packet-switched networks that, for its experiments, introduced the random geometric topology model now called the Waxman model (nodes placed in the plane, edge probability decaying exponentially with distance). The classic communication-network topology generator.

67. **Medina, A.; Lakhina, A.; Matta, I.; Byers, J.** "BRITE: An Approach to Universal Topology Generation." *Proceedings of the Ninth International Symposium on Modeling, Analysis and Simulation of Computer and Telecommunication Systems (MASCOTS 2001)*, IEEE, 2001, pp. 346–353. DOI: 10.1109/MASCOT.2001.948886.
   Summary: Describes the BRITE topology generator, a single extensible tool combining several generation models (Waxman, Barabási–Albert, hierarchical top-down/bottom-up) and export formats for network simulators. Convenient citable source for synthetic Internet-like topologies.

68. **Johnson, D. S.** "A Theoretician's Guide to the Experimental Analysis of Algorithms." In: Goldwasser, M. H., Johnson, D. S., McGeoch, C. C. (eds.) *Data Structures, Near Neighbor Searches, and Methodology: Fifth and Sixth DIMACS Implementation Challenges*, DIMACS Series vol. 59, AMS, 2002, pp. 215–250. DOI: 10.1090/dimacs/059/11. (Pages 215–250 per Crossref and OpenAlex; one BibTeX listing gives 215–251. Editor names from memory, unverified.)
   Summary: Abstract: informal discussion of the issues in analysing algorithms experimentally, based on more than a decade of experimentation, surveying and refereeing; structured as principles, pitfalls and "pet peeves" (the count of ten principles is recalled, not re-verified). The standard methodological reference for designing and reporting experiments: reproducibility, instance selection, variance, and comparability.

69. **McGeoch, C. C.** *A Guide to Experimental Algorithmics.* Cambridge University Press, 2012. ISBN 978-1-107-00173-2 (hardback), 978-0-521-17301-8 (paperback). DOI: 10.1017/CBO9780511843747.
   Summary: Textbook on designing algorithmic experiments: choosing performance indicators, experimental designs, test-instance generation, variance reduction, tuning and data analysis. Companion resources (AlgLab) at www.cs.amherst.edu/alglab.

70. **Sanders, P.** "Algorithm Engineering – An Attempt at a Definition." In: Albers, S., Alt, H., Näher, S. (eds.) *Efficient Algorithms: Essays Dedicated to Kurt Mehlhorn on the Occasion of His 60th Birthday*, LNCS 5760, Springer, 2009, pp. 321–340. DOI: 10.1007/978-3-642-03456-5_22.
   Summary: Defines algorithm engineering as a general methodology in which design, analysis, implementation and experimental evaluation form a feedback cycle, supported by realistic models, algorithm libraries and benchmark instance collections. Provides the methodological framing for a thesis that both develops and experimentally analyses algorithms.

71. **Müller-Hannemann, M.; Schirra, S. (eds.)** *Algorithm Engineering: Bridging the Gap between Algorithm Theory and Practice.* LNCS 5971 (LNCS no. unverified), Springer, 2010. DOI: 10.1007/978-3-642-14866-8.
   Summary: Book-length treatment of the algorithm-engineering cycle (modelling, design, analysis, implementation, libraries, experiments, case studies including shortest paths). Editors, title, year and DOI confirmed via Crossref; chapter-level details not checked.

---

## Notes and caveats

- Total: 71 numbered sources (several entries also give the conference/journal twin of the same work).
- Preprints (not peer-reviewed at time of checking): 4 (Madkour et al.), 8 (Bläsius et al.), 47 (Zhang et al. 2023), 55 (Choudhary et al. 2026).
- No DOI could be confirmed for 9, 10, 11, 13, 62, 63; stable URLs or plain citations are given instead. None of the DOIs listed above were invented; each was returned by Crossref/OpenAlex or a DBLP/publisher record in this session.
- Springer LNCS volume numbers and ACM JEA article numbers flagged "unverified" should be checked on the publisher page.
- Numeric performance claims not tagged "Abstract:" or "Survey Table 1:" are tagged as recalled and should be re-read in the source before being quoted in the thesis. Results from different papers were measured on different machines and graphs; only Survey Table 1 is a like-for-like comparison.
- Correction to the brief: the EDBT 2020 paper (source 50) is by Qi, Wang, Zhang, Zhao; the ICDE 2021 paper (source 51) is by Huang, Wang, Zhao, Li.
- Dynamic CH for mobile devices is covered inside source 22 (Transportation Science 2012) rather than as a separate entry; "Ouyang et al." is source 43 and "Zhang et al. VLDB" is source 45.
