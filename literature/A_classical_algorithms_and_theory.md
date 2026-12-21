# Literature base, slice A: classical algorithms, data structures and theory

Thesis: "Development and analysis of algorithms for finding shortest paths in network systems"
Compiled 2026-12-07. 53 sources.

Notation: n = vertices, m = edges, C or W = maximum (integer) edge weight, L = maximum shortest-path distance, d = maximum degree.

Verification legend (applies to bibliographic data, i.e. authors / title / venue / pages / DOI):
- [V] confirmed on a publisher page, Crossref record, arXiv page or EMS/Springer/SIAM/INFORMS page.
- [V2] confirmed only through secondary bibliographic listings (Wikipedia reference, RePEc, Scilit, BibBase, reference lists of other papers). Details agree across sources but the DOI should be clicked once before final submission.
- "unverified" marks an individual field that could not be confirmed.

Complexity bounds in the summaries are the standard published bounds; where the bound was read directly from the abstract during this search it is the one stated on the arXiv/publisher page.

---

## 1. Foundational algorithms

1. **Dijkstra, E. W.** "A note on two problems in connexion with graphs." *Numerische Mathematik* 1, 269-271 (1959). DOI: 10.1007/BF01386390. [V]
   Introduces the label-setting algorithm for single-source shortest paths with non-negative weights (and, as the first problem, a minimum spanning tree construction). The original array-based formulation runs in O(n^2); all later heap-based variants (O((n+m) log n) with a binary heap, O(m + n log n) with a Fibonacci heap) are implementations of this scheme.

2. **Bellman, R.** "On a routing problem." *Quarterly of Applied Mathematics* 16(1), 87-90 (1958). DOI: 10.1090/qam/102435. [V2] (earlier RAND paper P-1000, 1956)
   Formulates the shortest-route problem through the functional equation of dynamic programming and solves it by successive approximation. This is the basis of the Bellman-Ford algorithm: at most n-1 rounds of relaxing all edges, O(nm) time, correct with negative edge weights when no negative cycle exists.

3. **Ford, L. R., Jr.** "Network Flow Theory." RAND Corporation Paper P-923, 14 August 1956. No DOI; scanned copy: https://apps.dtic.mil/sti/pdfs/AD0422842.pdf. [V2]
   RAND report containing the generic edge-relaxation ("labeling") method for shortest paths, in which labels are repeatedly corrected along any violating arc. It is the "Ford" half of Bellman-Ford; Ford gave no fixed scan order, so the O(nm) bound is due to the Bellman/Moore ordering. Schrijver (item 52) dates and discusses this report.

4. **Moore, E. F.** "The shortest path through a maze." In *Proceedings of an International Symposium on the Theory of Switching, Part II* (symposium held 1957), Harvard University Press, Cambridge, MA, 1959, pp. 285-292 (also cited as Annals of the Computation Laboratory of Harvard University, vol. 30). No DOI. [V2]
   Presents a group of algorithms for shortest paths in mazes/graphs, including breadth-first search for unit weights (O(n+m)) and a queue-based label-correcting procedure for weighted graphs, which is why the queue variant of Bellman-Ford is often called Bellman-Ford-Moore. Series/volume naming differs between catalogues; pages and year agree.

5. **Floyd, R. W.** "Algorithm 97: Shortest path." *Communications of the ACM* 5(6), 345 (1962). DOI: 10.1145/367766.368168. [V2]
   One-page ALGOL procedure for all-pairs shortest paths by dynamic programming over intermediate vertices. Runs in Theta(n^3) time and Theta(n^2) space, handles negative weights (no negative cycles), and builds directly on Warshall's transitive-closure theorem.

6. **Warshall, S.** "A theorem on Boolean matrices." *Journal of the ACM* 9(1), 11-12 (1962). DOI: 10.1145/321105.321107. [V2]
   Proves the theorem behind the O(n^3) bit-matrix transitive closure algorithm with a single triple loop. Floyd's algorithm is the (min,+) generalisation, hence "Floyd-Warshall".

7. **Johnson, D. B.** "Efficient algorithms for shortest paths in sparse networks." *Journal of the ACM* 24(1), 1-13 (1977). DOI: 10.1145/321992.321993. [V2]
   Gives the reweighting technique (potentials from one Bellman-Ford run) that turns negative weights into non-negative ones, so that APSP is solved by n runs of Dijkstra. With d-ary heaps the paper obtains O(nm log_{2+m/n} n)-type bounds for sparse graphs; with Fibonacci heaps the method gives O(nm + n^2 log n). Also gives an asymptotically optimal single-source algorithm for dense-enough non-negative networks.

8. **Hart, P. E.; Nilsson, N. J.; Raphael, B.** "A formal basis for the heuristic determination of minimum cost paths." *IEEE Transactions on Systems Science and Cybernetics* 4(2), 100-107 (1968). DOI: 10.1109/TSSC.1968.300136. [V2]
   Introduces A*, ordering nodes by f = g + h. Proves that with an admissible heuristic A* returns an optimal path and, with a consistent heuristic, expands no more nodes than any other admissible algorithm using the same information. With h = 0 it reduces to Dijkstra's algorithm.

9. **Dantzig, G. B.** "On the shortest route through a network." *Management Science* 6(2), 187-190 (1960). DOI: 10.1287/mnsc.6.2.187. [V]
   Describes a label-setting shortest-route method that assumes arcs out of every node are pre-sorted by length; after sorting, the number of comparisons is O(n^2 log n)-type in the original analysis. Historically significant as an independent derivation of the greedy principle and as the linear-programming view of shortest paths.

10. **Nicholson, T. A. J.** "Finding the shortest route between two points in a network." *The Computer Journal* 9(3), 275-280 (1966). DOI: 10.1093/comjnl/9.3.275. [V2]
    First bidirectional variant of Dijkstra's algorithm: searches grow simultaneously from source and target and stop with a correct termination condition based on the two frontier radii rather than on first meeting. Worst-case complexity equals Dijkstra's, but the explored region is typically much smaller for point-to-point queries.

11. **Pohl, I.** "Bi-directional search." In *Machine Intelligence 6*, Edinburgh University Press, 1971, pp. 127-140. No DOI; copy at https://aitopics.org/doc/classics:49B0B811. [V2] (editors of the volume: unverified)
    Summarises Pohl's 1969 Stanford thesis on bidirectional and heuristic search. Analyses when bidirectional search reduces work (roughly from b^d to 2·b^{d/2} node expansions in a uniform tree model) and proposes the cardinality-comparison strategy of always expanding the smaller frontier.

12. **Pape, U.** "Implementation and efficiency of Moore-algorithms for the shortest route problem." *Mathematical Programming* 7, 212-222 (1974). DOI: 10.1007/BF01585517. [V]
    Compares data structures for Moore-type label-correcting methods and proposes the deque rule (D'Esopo-Pape): a node entering the candidate list for the first time goes to the back, a re-entering node to the front. Exponential in the worst case but empirically among the fastest methods on sparse, road-like networks.

13. **Bertsekas, D. P.** "A simple and fast label correcting algorithm for shortest paths." *Networks* 23(8), 703-709 (1993). DOI: 10.1002/net.3230230808. [V2]
    Proposes the Small-Label-First (SLF) rule for the Bellman-Ford-Moore queue: a node is inserted at the front if its label is not larger than that of the current front node, otherwise at the back. Retains polynomial worst-case behaviour of queue-based Bellman-Ford (O(nm)) while reducing the number of iterations in experiments; it is the standard optimisation applied to what is popularly called SPFA.

14. **Dial, R. B.** "Algorithm 360: shortest-path forest with topological ordering [H]." *Communications of the ACM* 12(11), 632-633 (1969). DOI: 10.1145/363269.363610. [V2]
    Implements Dijkstra's algorithm with an array of buckets indexed by distance value instead of a comparison-based queue. For integer weights bounded by C this gives O(m + nC) time and O(n + C) space with circular buckets, the starting point for radix heaps and multi-level bucket structures.

---

## 2. Priority queues for Dijkstra and experimental studies

15. **Williams, J. W. J.** "Algorithm 232: Heapsort." *Communications of the ACM* 7(6), 347-348 (1964). DOI: 10.1145/512274.3734138. [V] (corrected 2026-12-07: the DOI 10.1145/512274.512284 given by some secondary sources belongs to "Algorithm 230: Matrix Permutation"; Crossref confirms 10.1145/512274.3734138 for Algorithm 232)
    Introduces the binary heap as an implicit array data structure with O(log n) insert and delete-min. Used as Dijkstra's priority queue it gives O((n + m) log n).

16. **Johnson, D. B.** "Priority queues with update and finding minimum spanning trees." *Information Processing Letters* 4(3), 53-57 (1975). DOI: 10.1016/0020-0190(75)90001-0. [V2] (DOI seen only in a reference list)
    Introduces d-ary heaps with a decrease-key ("update") operation: decrease-key O(log_d n), delete-min O(d log_d n). Choosing d = max(2, m/n) gives Dijkstra and Prim in O(m log_{m/n} n), which is O(m) for m = Omega(n^{1+eps}).

17. **Fredman, M. L.; Tarjan, R. E.** "Fibonacci heaps and their uses in improved network optimization algorithms." *Journal of the ACM* 34(3), 596-615 (1987). DOI: 10.1145/28869.28874. [V2] (conference version FOCS 1984)
    Fibonacci heaps support insert and decrease-key in O(1) amortised and delete-min in O(log n) amortised time. This yields Dijkstra in O(m + n log n), the long-standing optimal bound for comparison-based algorithms that output vertices in sorted distance order, and APSP in O(nm + n^2 log n).

18. **Fredman, M. L.; Sedgewick, R.; Sleator, D. D.; Tarjan, R. E.** "The pairing heap: a new form of self-adjusting heap." *Algorithmica* 1, 111-129 (1986). DOI: 10.1007/BF01840439. [V]
    Proposes a simple self-adjusting heap intended as a practical alternative to Fibonacci heaps. Proves O(log n) amortised time for all operations and conjectures O(1) decrease-key (later shown false in general); in practice pairing heaps are among the fastest structures for Dijkstra with decrease-key.

19. **Ahuja, R. K.; Mehlhorn, K.; Orlin, J. B.; Tarjan, R. E.** "Faster algorithms for the shortest path problem." *Journal of the ACM* 37(2), 213-223 (1990). DOI: 10.1145/77600.77615. [V]
    Introduces the radix heap (called "redistributive heap" in the 1988 technical report) for Dijkstra with integer weights in [0, C]. One-level radix heap: O(m + n log C); two-level: O(m + n log C / log log C); combined with Fibonacci heaps: O(m + n sqrt(log C)).

20. **Thorup, M.** "Undirected single-source shortest paths with positive integer weights in linear time." *Journal of the ACM* 46(3), 362-394 (1999). DOI: 10.1145/316542.316548. [V2]
    First deterministic O(m) time and space SSSP algorithm for undirected graphs with positive integer weights on the word RAM. Avoids the sorting bottleneck of Dijkstra by visiting vertices in an order derived from a component hierarchy rather than in increasing distance order.

21. **Thorup, M.** "Integer priority queues with decrease key in constant time and the single source shortest paths problem." *Journal of Computer and System Sciences* 69(3), 330-353 (2004). DOI: 10.1016/j.jcss.2004.04.003. [V] (conference version STOC 2003, pp. 149-158, DOI 10.1145/780542.780566)
    Gives a deterministic integer priority queue with O(1) decrease-key and O(log log n) delete-min, yielding directed SSSP in O(m + n log log n) on the word RAM, and O(m + n log log C) for weights bounded by C. Still the best general bound for directed graphs with integer weights.

22. **Pettie, S.; Ramachandran, V.** "A shortest path algorithm for real-weighted undirected graphs." *SIAM Journal on Computing* 34(6), 1398-1431 (2005). DOI: 10.1137/S0097539702419650. [V]
    Extends Thorup's hierarchy approach to the comparison-addition model for real weights on undirected graphs. After preprocessing of O(MST(m,n) + min{n log n, n log log r}) (r = ratio of max to min edge weight), each SSSP query runs in O(m log alpha(m,n)); cited by Duan et al. as O(m alpha(m,n) + min{n log n, n log log r}) overall. Exact decomposition of the bound should be quoted from the paper itself.

23. **Cherkassky, B. V.; Goldberg, A. V.; Radzik, T.** "Shortest paths algorithms: theory and experimental evaluation." *Mathematical Programming* 73, 129-174 (1996). DOI: 10.1007/BF02592101. [V] (conference version SODA 1994)
    The reference experimental study of SSSP codes: Bellman-Ford-Moore variants, Pape and two-queue (Pallottino) methods, threshold algorithm, Dijkstra with binary/Fibonacci heaps and single/double/overflow buckets, plus the authors' new topological-ordering algorithms (GOR). Shows that no single algorithm dominates on all graph families; bucket-based Dijkstra (double buckets) is the most robust for non-negative weights, while deque-based methods can degrade badly on adversarial inputs. Its generators and code (SPLIB) became standard benchmarks.

24. **Zhan, F. B.; Noon, C. E.** "Shortest path algorithms: an evaluation using real road networks." *Transportation Science* 32(1), 65-73 (1998). DOI: 10.1287/trsc.32.1.65. [V]
    Evaluates 15 of the Cherkassky-Goldberg-Radzik implementations on real US road networks instead of synthetic graphs. Recommends Pape's deque (PAPE) and the two-queue algorithm (TWOQ) for one-to-all problems on road networks and bucket-based Dijkstra variants for one-to-one / one-to-some queries.

25. **Larkin, D. H.; Sen, S.; Tarjan, R. E.** "A back-to-basics empirical study of priority queues." In *Proceedings of the 16th Workshop on Algorithm Engineering and Experiments (ALENEX 2014)*, SIAM, pp. 61-72. DOI: 10.1137/1.9781611973198.7. arXiv:1403.0252. [V]
    Benchmarks over a dozen heap variants (implicit d-ary, pairing, Fibonacci, rank-pairing, violation, quake, strict Fibonacci heaps and others) on synthetic workloads and Dijkstra/Nagamochi-Ibaraki traces. Wall-clock time correlates strongly with L1 cache-miss rate rather than with amortised bounds; simple structures (implicit d-ary heaps, pairing heaps) generally beat theoretically superior ones, and some random insert/delete sequences are shown to be degenerate benchmarks.

---

## 3. Recent theoretical breakthroughs (2010-2026) and their experimental evaluation

26. **Duan, R.; Mao, J.; Mao, X.; Shu, X.; Yin, L.** "Breaking the sorting barrier for directed single-source shortest paths." In *Proceedings of the 57th Annual ACM Symposium on Theory of Computing (STOC '25)*, pp. 36-44 (2025). DOI: 10.1145/3717823.3718179. arXiv:2504.17033. [V] (STOC 2025 Best Paper, per MPI-INF and Tsinghua announcements)
    Deterministic O(m log^{2/3} n) algorithm for SSSP on directed graphs with real non-negative weights in the comparison-addition model. First result to beat Dijkstra's O(m + n log n) on sparse directed graphs, showing Dijkstra is not optimal for SSSP when the sorted order is not required. Core routine is the recursive Bounded Multi-Source Shortest Path (BMSSP) procedure, which combines Dijkstra-style and Bellman-Ford-style relaxation with frontier reduction via "pivots".

27. **Duan, R.; Mao, X.; Shu, X.; Yin, L.** "A faster directed single-source shortest path algorithm." In *53rd International Colloquium on Automata, Languages, and Programming (ICALP 2026)*, LIPIcs vol. 374, article 81, pp. 81:1-81:23 (2026). DOI: 10.4230/LIPIcs.ICALP.2026.81. arXiv:2602.07868. [V]
    Improves item 26 to deterministic O(m sqrt(log n) + sqrt(m n log n log log n)) time for directed graphs with real non-negative weights. For sparse graphs this is O(m sqrt(log n log log n)), matching the best undirected bound.

28. **Duan, R.; Mao, J.; Shu, X.; Yin, L.** "A randomized algorithm for single-source shortest path on undirected real-weighted graphs." In *2023 IEEE 64th Annual Symposium on Foundations of Computer Science (FOCS)*, pp. 484-492 (2023). DOI: 10.1109/FOCS57990.2023.00035. arXiv:2307.04139. [V]
    Randomized O(m sqrt(log n · log log n)) algorithm for undirected SSSP with real non-negative weights in the comparison-addition model. First algorithm to break the O(m + n log n) bound for real-weighted undirected sparse graphs; direct precursor of item 26.

29. **Yan, S.** "Lossless derandomization for undirected single-source shortest paths and approximate distance oracles." arXiv:2510.12598 (submitted 14 October 2025). https://arxiv.org/abs/2510.12598. [V] (peer-reviewed venue: unverified; cited as [Yan26] by Duan et al. 2026)
    Derandomizes item 28 without loss: deterministic O(m sqrt(log n log log n)) comparison-addition algorithm for undirected non-negative SSSP, whereas the folklore derandomization would be dominated by Dijkstra. Achieves average ball size Theta(n/r) in the underlying clustering.

30. **Haeupler, B.; Hladík, R.; Rozhoň, V.; Tarjan, R. E.; Tětek, J.** "Universal optimality of Dijkstra via beyond-worst-case heaps." In *2024 IEEE 65th Annual Symposium on Foundations of Computer Science (FOCS)*, pp. 2099-2130 (2024). DOI: 10.1109/FOCS61266.2024.00125. arXiv:2311.11793. [V] (FOCS 2024 Best Paper, per a later citing paper)
    Proves that Dijkstra's algorithm equipped with a heap having the "working-set property" is universally optimal for the distance-ordering problem: on every graph topology its running time is within a constant factor of the best possible algorithm for that topology, over worst-case weights. Complements item 26: Dijkstra is optimal when the sorted order of vertices is required, but not for computing distances alone.

31. **Bernstein, A.; Nanongkai, D.; Wulff-Nilsen, C.** "Negative-weight single-source shortest paths in near-linear time." In *2022 IEEE 63rd Annual Symposium on Foundations of Computer Science (FOCS)*, pp. 600-611 (2022). DOI: 10.1109/FOCS54457.2022.00063. Journal version: *Journal of the ACM* 72(4), 1-34 (2025), DOI: 10.1145/3742890. arXiv:2203.03456. [V]
    Randomized O(m log^8(n) log W) algorithm for SSSP with negative integer weights, the first near-linear bound and a purely combinatorial one (low-diameter decomposition plus recursive scaling), with no continuous optimisation or dynamic algebra. Improves on the decades-old O(m sqrt(n) log W) scaling bounds.

32. **Bringmann, K.; Cassis, A.; Fischer, N.** "Negative-weight single-source shortest paths in near-linear time: now faster!" In *2023 IEEE 64th Annual Symposium on Foundations of Computer Science (FOCS)*, pp. 515-538 (2023). DOI: 10.1109/FOCS57990.2023.00038. arXiv:2304.05279. [V]
    Refines item 31 to O((m + n log log n) log^2(n) log(nW)) randomized time, saving nearly six logarithmic factors. Also gives improved negative-cycle detection and a simplified, more implementable decomposition.

33. **Fineman, J. T.** "Single-source shortest paths with negative real weights in Õ(mn^{8/9}) time." In *Proceedings of the 56th Annual ACM Symposium on Theory of Computing (STOC 2024)*, pp. 3-14 (2024). DOI: 10.1145/3618260.3649614. arXiv:2311.02520. [V]
    First strongly polynomial improvement over Bellman-Ford's O(mn) for real (not integer) negative weights in roughly 70 years: randomized Õ(mn^{8/9}) time with high probability. Works by repeatedly eliminating negative edges via "remote" sets and hop-bounded Dijkstra/Bellman-Ford hybrids.

34. **Huang, Y.; Jin, P.; Quanrud, K.** "Faster single-source shortest paths with negative real weights via proper hop distance." In *Proceedings of the 2025 Annual ACM-SIAM Symposium on Discrete Algorithms (SODA 2025)*, SIAM. arXiv:2407.04872 (DOI 10.48550/arXiv.2407.04872). [V for arXiv; SODA pages and SIAM DOI: unverified]
    Improves Fineman's bound to Õ(mn^{4/5}) randomized time. Key idea: "proper" walks in which all negative edges are distinct, and the associated proper hop distance.

35. **Huang, Y.; Jin, P.; Quanrud, K.** "Faster negative length shortest paths by bootstrapping hop reducers." arXiv:2506.00428 (submitted 31 May 2025; arXiv comments state it is the SODA 2026 paper). https://arxiv.org/abs/2506.00428. [V for arXiv; proceedings pages/DOI: unverified]
    Randomized Õ(mn^{3/4} + m^{4/5} n) time for real-weighted SSSP with negative edges, i.e. Õ(mn^{3/4}) for m >= n^{5/4}. Constant-hop reducers for small subgraphs are iteratively amplified ("bootstrapped") to the whole graph.

36. **Li, G. Z.; Li, J.; Rao, S.; Zhang, J.** "Shortcutting for negative-weight shortest path." arXiv:2511.12714 (submitted 16 November 2025). https://arxiv.org/abs/2511.12714. [V for arXiv; preprint, peer-reviewed venue unverified]
    O(n^{2.5} log^{4.5} n) time algorithm for real-weighted SSSP with negative edges, improving on items 33-35 for dense graphs via a shortcutting procedure. Search results also surfaced February 2026 preprints (arXiv:2602.16638, arXiv:2602.16153) claiming n^{2+o(1)} time; those were not opened and are NOT verified here.

37. **Chen, L.; Kyng, R.; Liu, Y. P.; Peng, R.; Probst Gutenberg, M.; Sachdeva, S.** "Maximum flow and minimum-cost flow in almost-linear time." In *2022 IEEE 63rd Annual Symposium on Foundations of Computer Science (FOCS)*, pp. 612-623 (2022). DOI: 10.1109/FOCS54457.2022.00064. arXiv:2203.00671. [V2]
    Computes exact maximum flow and minimum-cost flow on directed graphs with polynomially bounded integer capacities/costs in m^{1+o(1)} time, via an interior-point method whose iterations are approximate min-ratio cycle queries on a dynamic data structure. As a corollary gives almost-linear-time negative-weight SSSP, though by a far less elementary route than item 31.

38. **Williams, R. R.** "Faster all-pairs shortest paths via circuit complexity." Conference: *Proceedings of the 46th Annual ACM Symposium on Theory of Computing (STOC 2014)*, pp. 664-673, DOI: 10.1145/2591796.2591811. Journal: *SIAM Journal on Computing* 47(5), 1965-1985 (2018), DOI: 10.1137/15M1024524. arXiv:1312.6680. [V]
    Randomized APSP algorithm for dense graphs with arbitrary real weights running in n^3 / 2^{Omega(sqrt(log n))} time, faster than n^3 / log^c n for every constant c. Uses the polynomial method from circuit complexity to speed up (min,+) matrix product; the first super-polylogarithmic shaving over Floyd-Warshall.

39. **Chan, T. M.** "More algorithms for all-pairs shortest paths in weighted graphs." *SIAM Journal on Computing* 39(5), 2075-2089 (2010). DOI: 10.1137/08071990X. [V] (conference version STOC 2007)
    Gives an O(n^3 log^3 log n / log^2 n) APSP algorithm for dense real-weighted graphs, the best "log-shaving" bound before Williams. Also gives truly subcubic algorithms for geometrically weighted graphs using fast matrix multiplication.

40. **Castro, L.; Clementino, T.; de Freitas, R.** "Implementation and brief experimental analysis of the Duan et al. (2025) algorithm for single-source shortest paths." arXiv:2511.03007 (v1 4 November 2025; v3 12 February 2026). https://arxiv.org/abs/2511.03007. [V for arXiv; preprint] (later versions drop the word "Brief" from the title)
    Faithful C++-level implementation of BMSSP, with a worst-case variant using O(n log^{1/3} n) space and a variant reducing memory to O(n). On sparse random graphs, grids and US road networks up to 10 million vertices, Dijkstra with a binary heap remains 3-4 times faster in all scenarios (about 3.69x on road networks); the authors estimate n would have to exceed roughly 10^67 for the worst-case implementation to win.

41. **Valko, D.; Paranjpe, R.; Marx Gómez, J.** "An empirical evaluation of BMSSP and Dijkstra's algorithm for the Lightning Network." arXiv:2509.13448 (v1 16 September 2025; 10 pages; v1 title: "Outperforming Dijkstra on sparse graphs: the Lightning Network use case"). https://arxiv.org/abs/2509.13448. [V for arXiv; preprint]
    Rust implementations compared on five Lightning Network topology snapshots, 100 randomized source nodes per snapshot. BMSSP showed higher runtimes than Dijkstra in every snapshot, with statistically significant differences; the authors conclude that asymptotic gains must be validated by systems-level evaluation.

42. **Deniz, E.; Sezer, E.** "Breaking the sorting barrier in practice: a comparative analysis of deterministic path planning for autonomous surface vessels." *Sakarya University Journal of Computer and Information Sciences* 9(4), 1080-1091 (2026). DOI: 10.35377/saucis.1853953. [V]
    Compares Dijkstra, A* and BMSSP over 120 simulation runs in a VRX/Gazebo unmanned-surface-vessel environment (Python implementations). A* had the lowest initial planning time (260.41 ms average); BMSSP explored the fewest nodes (22,594 average) but had the highest average planning time (1,827.31 ms) due to bookkeeping overhead. Path length, smoothness and mission time did not differ significantly.

43. **Makowski, C.; Guter, W.; Russell, T.; Saragih, A.; Castro, L.** "BMSSPy: a Python package and empirical comparison of bounded multi-source shortest path algorithm." SSRN preprint, abstract id 5777186. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5777186. [V2: details taken from the SSRN listing shown in search results; the page itself was not opened; year (2025/2026): unverified]
    Presents an open-source Python/C++ BMSSP package and benchmarks it. Reported result: on a 200,000-node graph BMSSP ran about 1.7x faster than NetworkX's Dijkstra and up to 3.5x faster than igraph's, while a highly optimised modified Dijkstra (SCGraph) was still fastest. The only located study reporting any BMSSP advantage, and only against non-optimised baselines.

---

## 4. Parallel SSSP

44. **Meyer, U.; Sanders, P.** "Δ-stepping: a parallelizable shortest path algorithm." *Journal of Algorithms* 49(1), 114-152 (2003). DOI: 10.1016/S0196-6774(03)00076-2. [V2] (conference version ESA 1998)
    Bucket-based label-correcting algorithm that interpolates between Dijkstra (Δ small) and Bellman-Ford (Δ large): vertices with tentative distance in the same width-Δ bucket are relaxed in parallel, with "light" and "heavy" edges treated separately. For random edge weights and maximum degree d, Δ = Theta(1/d) gives O(n + m + d·L) expected sequential work, i.e. linear average-case time on many graph classes, with good parallel speed-up.

45. **Harish, P.; Narayanan, P. J.** "Accelerating large graph algorithms on the GPU using CUDA." In *High Performance Computing - HiPC 2007*, Lecture Notes in Computer Science vol. 4873, Springer, pp. 197-208 (2007). DOI: 10.1007/978-3-540-77220-0_21. [V]
    First widely cited CUDA implementations of BFS, SSSP and APSP using a compact adjacency-list layout and a Bellman-Ford-style all-vertex relaxation per iteration. Reports SSSP on a 10-million-vertex graph in about 1.5 s on a GeForce 8800 GTX; graphs beyond about 12 million vertices (average degree 6) did not fit in GPU memory. Not work-efficient: O(n) work per iteration regardless of frontier size.

46. **Davidson, A. A.; Baxter, S.; Garland, M.; Owens, J. D.** "Work-efficient parallel GPU methods for single-source shortest paths." In *2014 IEEE 28th International Parallel and Distributed Processing Symposium (IPDPS)*, pp. 349-359 (2014). DOI: 10.1109/IPDPS.2014.45. [V2]
    Proposes three GPU SSSP methods that process only the active frontier: Workfront Sweep, Near-Far (a two-bucket Δ-stepping simplification) and Bucketing. Near-Far gives the best performance on GPUs of the time and outperforms earlier parallel methods including Harish-Narayanan-style full sweeps; it became the basis of SSSP in the Gunrock framework.

47. **Blelloch, G. E.; Gu, Y.; Sun, Y.; Tangwongsan, K.** "Parallel shortest paths using radius stepping." In *Proceedings of the 28th ACM Symposium on Parallelism in Algorithms and Architectures (SPAA 2016)*, pp. 443-454 (2016). DOI: 10.1145/2935764.2935765. arXiv:1602.03881 (titled "Parallel shortest-paths using radius stepping"). [V]
    Radius-stepping chooses the step size per round from precomputed vertex radii (distance to the ρ-th nearest vertex), giving worst-case guarantees that Δ-stepping lacks. After preprocessing that adds shortcut edges, undirected SSSP runs in O(m log n) work and O((n/ρ) log n log(ρL)) depth, a tunable work-depth trade-off.

48. **Dong, X.; Gu, Y.; Sun, Y.; Zhang, Y.** "Efficient stepping algorithms and implementations for parallel shortest paths." In *Proceedings of the 33rd ACM Symposium on Parallelism in Algorithms and Architectures (SPAA '21)*, pp. 184-197 (2021). DOI: 10.1145/3409964.3461782. arXiv:2105.06145. [V] (some author-hosted PDFs print a different, incorrect DOI 10.1145/3350755.3400227; the Crossref record is the one given here)
    Unifies Dijkstra, Bellman-Ford, Δ-stepping and radius-stepping in one "stepping algorithm" framework built on a lazy-batched priority queue (LaB-PQ) abstraction. Introduces ρ-stepping (extract the ρ closest frontier vertices per step) and Δ*-stepping with new work/span bounds, and shows on social, web and road graphs that the resulting implementations are competitive with or faster than prior state-of-the-art codes (GAPBS, Galois, Julienne, Ligra) while being much less sensitive to parameter tuning.

---

## 5. Standard textbooks and history

49. **Cormen, T. H.; Leiserson, C. E.; Rivest, R. L.; Stein, C.** *Introduction to Algorithms*, 4th edition. MIT Press, Cambridge, MA, 2022. ISBN 978-0-262-04630-5. 1312 pages (some listings: 1332). https://mitpress.mit.edu/9780262046305/ (URL form unverified; ISBN confirmed via WorldCat/MIT Press Bookstore). [V2]
    Standard reference for the relaxation framework and correctness proofs of Bellman-Ford (O(nm)), DAG shortest paths (O(n+m)), Dijkstra (O((n+m) log n) binary heap, O(m + n log n) Fibonacci heap), Floyd-Warshall (Theta(n^3)) and Johnson's algorithm (O(nm + n^2 log n)), plus chapters on heaps and amortised analysis. Chapter numbers should be taken from the physical book (not checked here).

50. **Ahuja, R. K.; Magnanti, T. L.; Orlin, J. B.** *Network Flows: Theory, Algorithms, and Applications*. Prentice Hall, Englewood Cliffs / Upper Saddle River, NJ, 1993. ISBN 0-13-617549-X (ISBN-13 978-0-13-617549-0). xv + 846 pages. [V2] (1993 Lanchester Prize)
    The most complete textbook treatment of shortest paths from the operations-research side: label-setting algorithms (Dijkstra, Dial's buckets, radix heaps, d-heaps, Fibonacci heaps) and label-correcting algorithms (FIFO, deque/Pape, negative-cycle detection, APSP) with unified complexity tables and many network applications.

51. **Sedgewick, R.; Wayne, K.** *Algorithms*, 4th edition. Addison-Wesley Professional, Upper Saddle River, NJ, 2011. ISBN 978-0-321-57351-3. 976 pages per publisher listing (955 pages appears in some catalogues: unverified). Companion site: https://algs4.cs.princeton.edu. [V2]
    Implementation-oriented text (Java) covering edge-weighted digraphs, indexed priority queues, eager and lazy Dijkstra (O(m log n)), acyclic shortest paths, and queue-based Bellman-Ford with negative-cycle detection. Useful as the reference for clean, testable baseline implementations.

52. **Schrijver, A.** "On the history of the shortest path problem." *Documenta Mathematica*, Extra Volume: Optimization Stories (ISMP 2012), 155-167 (2012). DOI: 10.4171/DMS/6/19. Open access: https://www.maths.tcd.ie/EMIS/journals/DMJDMV/vol-ismp/32_schrijver-alexander-sp.html. [V]
    Authoritative historical account: matrix methods (1946-1953), Shimbel (1955), the LP view (1955-1957), Ford (1956), Dantzig (1958/1960), Bellman (1958), Moore (1959) and Dijkstra (1959). Establishes correct attribution and dating for the algorithms in section 1 and is the proper citation for priority claims.

53. **Mehlhorn, K.; Sanders, P.** *Algorithms and Data Structures: The Basic Toolbox*. Springer, Berlin, Heidelberg, 2008. DOI: 10.1007/978-3-540-77978-0. ISBN 978-3-540-77977-3. [V] (successor: Sanders, Mehlhorn, Dietzfelbinger, Dementiev, *Sequential and Parallel Algorithms and Data Structures*, Springer 2019, ISBN 978-3-030-25208-3)
    Algorithm-engineering textbook with a full chapter on shortest paths: Dijkstra with addressable priority queues, monotone integer queues (bucket and radix heaps), average-case linear-time analysis, Bellman-Ford, APSP with potentials, and an introduction to point-to-point speed-up techniques. Bridges asymptotic analysis and practical implementation concerns such as cache behaviour.

---

## Caveats

- DBLP was unreachable (bot protection) and the Crossref query endpoint rate-limited part-way through, so entries marked [V2] rest on agreeing secondary listings rather than on the publisher/Crossref record. Items 15 (Williams 1964) and 16 (Johnson 1975) were later re-checked against Crossref: item 15 was corrected, item 16 is confirmed.
- No DOI exists for items 3 (Ford, RAND report), 4 (Moore, proceedings chapter) and 11 (Pohl, book chapter); none was invented.
- Items 34 and 35: SODA proceedings page ranges and SIAM DOIs not confirmed; cite arXiv ids until checked on epubs.siam.org.
- Items 29, 36, 40, 41, 43 are preprints (arXiv/SSRN) without confirmed peer-reviewed venues; item 43 was not opened at all. Item 42 is the only peer-reviewed BMSSP evaluation found, and it is a small Python-level robotics study, not a large-scale benchmark.
- Item 22: the exact form of the Pettie-Ramachandran bound differs between citing papers; quote from the original.
- Item 23: the summary of findings (double buckets robust, GOR algorithms) is the standard reading of the paper and was not re-read from the full text during this search.
- Not included because not verified in this pass: Goldberg's 1995 scaling algorithm, Zwick's 2002 APSP via matrix multiplication, Gallo-Pallottino 1988 survey, Bannister-Eppstein randomized Bellman-Ford, and the 2026 n^{2+o(1)} negative-weight preprints.
