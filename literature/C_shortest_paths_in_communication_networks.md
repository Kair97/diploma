# Literature base, slice C: shortest paths in communication / computer network systems + AITU thesis requirements

Compiled 2026-12-07. Thesis: "Development and analysis of algorithms for finding shortest paths in network systems".

**How details were verified.** Journal/conference items and RFCs: bibliographic metadata (authors, title, venue, volume/issue/pages, year, DOI) taken from Crossref API records (api.crossref.org) and/or DBLP / publisher pages returned by web search. Books: publisher or library-catalogue pages. Anything not confirmed is marked *unverified*. The 2-4 sentence summaries are my own descriptions of each work's well-known contribution (not quotations) - check against the paper before quoting specifics such as complexity bounds.

---

# PART 1 - Verified sources (55 main entries + extras)

## Topic 1. Routing protocols built on shortest paths

1. **J. Moy.** "OSPF Version 2." RFC 2328 (Internet Standard STD 54), April 1998. DOI: 10.17487/RFC2328. https://www.rfc-editor.org/rfc/rfc2328
   Specification of the dominant link-state interior gateway protocol. Every router floods link-state advertisements, builds an identical link-state database and runs Dijkstra's algorithm (section 16) to compute a shortest-path tree rooted at itself. The primary normative reference for how SPF is used in real IP networks (areas, cost metric, equal-cost paths).

2. **R. W. Callon.** "Use of OSI IS-IS for Routing in TCP/IP and Dual Environments." RFC 1195, December 1990. DOI: 10.17487/RFC1195. https://www.rfc-editor.org/rfc/rfc1195
   Extends the ISO 10589 IS-IS link-state protocol to carry IP reachability ("Integrated IS-IS"). Includes an annex describing the SPF (Dijkstra) computation with TENT/PATHS lists. IS-IS is the IGP used in most large ISP backbones, so this is the second key link-state reference. (ISO/IEC 10589 itself: not separately verified here.)

3. **G. Malkin.** "RIP Version 2." RFC 2453 (Internet Standard STD 56), November 1998. DOI: 10.17487/RFC2453. https://www.rfc-editor.org/rfc/rfc2453
   Specifies the classic distance-vector protocol based on the distributed Bellman-Ford algorithm, with hop-count metric and infinity = 16. Section 3 gives a tutorial derivation of distance-vector routing, the count-to-infinity problem and the split-horizon / poisoned-reverse / triggered-update remedies.

4. **Y. Rekhter (Ed.), T. Li (Ed.), S. Hares (Ed.).** "A Border Gateway Protocol 4 (BGP-4)." RFC 4271, January 2006. DOI: 10.17487/RFC4271. https://www.rfc-editor.org/rfc/rfc4271
   The inter-domain path-vector protocol of the Internet. Relevant as the contrast case: BGP selects routes by policy and AS-path attributes rather than a pure shortest-path metric, and carries the full path to avoid loops instead of relying on distance alone.

5. **J. J. Garcia-Luna-Aceves.** "Loop-free routing using diffusing computations." IEEE/ACM Transactions on Networking, vol. 1, no. 1, pp. 130-141, 1993. DOI: 10.1109/90.222913.
   Presents DUAL, a family of distributed shortest-path algorithms that are loop-free at every instant using feasibility conditions and diffusing computations (after Dijkstra-Scholten). Theoretical basis of Cisco's EIGRP; shows how distance-vector routing can avoid count-to-infinity without link-state flooding.

6. **J. M. McQuillan, I. Richer, E. C. Rosen.** "The New Routing Algorithm for the ARPANET." IEEE Transactions on Communications, vol. 28, no. 5, pp. 711-719, May 1980. DOI: 10.1109/TCOM.1980.1094721.
   Describes the 1979 replacement of ARPANET's original distributed Bellman-Ford routing by link-state routing with flooding and an SPF computation at each node. Historically the origin of link-state routing; it also describes incremental recomputation of the shortest-path tree after a single link change (the ancestor of iSPF).

7. **A. Khanna, J. Zinky.** "The revised ARPANET routing metric." Proc. ACM SIGCOMM '89; ACM SIGCOMM Computer Communication Review, vol. 19, no. 4, pp. 45-56, August 1989. DOI: 10.1145/75247.75252 (proceedings DOI 10.1145/75246.75252).
   Analyses the routing oscillations caused by the delay-based SPF metric and introduces the hop-normalised (HN-SPF) metric. Classic evidence that the choice of link weights, not just the shortest-path algorithm, determines network behaviour.

8. **C. Cheng, R. Riley, S. P. R. Kumar, J. J. Garcia-Luna-Aceves.** "A loop-free extended Bellman-Ford routing protocol without bouncing effect." Proc. ACM SIGCOMM '89; ACM SIGCOMM Computer Communication Review, vol. 19, no. 4, pp. 224-236, August 1989. DOI: 10.1145/75247.75269.
   Studies the bouncing and count-to-infinity pathologies of distributed Bellman-Ford and proposes an extended version using predecessor information. A good primary citation for the convergence problems of distance-vector shortest-path computation.

9. **J. F. Kurose, K. W. Ross.** *Computer Networking: A Top-Down Approach*, 8th ed. Hoboken, NJ: Pearson, 2021 (copyright year as given by WorldCat/Pearson). ISBN 978-0-13-668155-7 (print); Global Edition ISBN 978-1-292-40546-9.
   Standard textbook. The network-layer control-plane chapter presents link-state (Dijkstra) and distance-vector (Bellman-Ford) algorithms side by side, with count-to-infinity, OSPF, BGP and SDN control. Suitable as a general textbook reference for definitions.

10. **A. S. Tanenbaum, N. Feamster, D. J. Wetherall.** *Computer Networks*, 6th ed. Pearson, 2021. ISBN 978-0-13-676405-2 (print); Global Edition ISBN 978-1-292-37401-7.
    Classic textbook; the network-layer chapter covers the optimality principle and sink trees, shortest-path routing, flooding, distance-vector and link-state routing, hierarchical routing and ad hoc routing.

11. **D. Medhi, K. Ramasamy.** *Network Routing: Algorithms, Protocols, and Architectures*, 2nd ed. Morgan Kaufmann (Elsevier), 2017. ISBN 978-0-12-800737-2. (1st ed. 2007, book DOI prefix 10.1016/B978-012088588-6.)
    The most complete single reference for this slice: shortest-path and widest-path algorithms, k-shortest paths, distance-vector/link-state/path-vector protocol families, traffic engineering (link-weight setting), QoS and MPLS constrained routing, router architectures.

12. **D. P. Bertsekas, R. G. Gallager.** *Data Networks*, 2nd ed. Englewood Cliffs, NJ: Prentice Hall, 1992. ISBN 0-13-200916-1. Full text made freely available by the author: https://web.mit.edu/dimitrib/www/datanets.html
    Chapter 5 (Routing) gives the rigorous treatment of shortest-path routing: Bellman-Ford, Dijkstra, Floyd-Warshall, the distributed asynchronous Bellman-Ford algorithm with convergence proof, stability of shortest-path routing, and optimal (flow-based) routing.

13. **C. L. Hedrick.** "Routing Information Protocol." RFC 1058, June 1988. DOI: 10.17487/RFC1058. https://www.rfc-editor.org/rfc/rfc1058
    The original RIP specification; its section 2 remains one of the clearest expositions of distance-vector (Bellman-Ford) routing and the counting-to-infinity problem.

14. **R. Bellman.** "On a routing problem." Quarterly of Applied Mathematics, vol. 16, no. 1, pp. 87-90, 1958. DOI: 10.1090/qam/102435.
    The dynamic-programming formulation of shortest paths (functional equation) that underlies Bellman-Ford and hence all distance-vector protocols.

## Topic 2. Incremental / dynamic SPF in link-state routers

15. **P. Narvaez, K.-Y. Siu, H.-Y. Tzeng.** "New dynamic algorithms for shortest path tree computation." IEEE/ACM Transactions on Networking, vol. 8, no. 6, pp. 734-746, 2000. DOI: 10.1109/90.893870.
    A framework that turns static SPT algorithms (Dijkstra, Bellman-Ford, D'Esopo-Pape) into dynamic ones that update an existing tree after link-weight changes, minimising both computation and the number of changes to the tree (routing stability). Directly motivated by OSPF/IS-IS routers.

16. **P. Narvaez, K.-Y. Siu, H.-Y. Tzeng.** "New dynamic SPT algorithm based on a ball-and-string model." IEEE/ACM Transactions on Networking, vol. 9, no. 6, pp. 706-718, December 2001. DOI: 10.1109/90.974525. (Conference version: IEEE INFOCOM '99, vol. 2, DOI 10.1109/INFCOM.1999.751488.)
    Uses a physical ball-and-string analogy to derive an incremental SPT update that moves whole subtrees at once; claimed to be the most efficient dynamic SPT algorithm of its time with minimal tree changes. A natural algorithm to implement and benchmark against full Dijkstra recomputation in the thesis.

17. **G. Ramalingam, T. Reps.** "An incremental algorithm for a generalization of the shortest-path problem." Journal of Algorithms, vol. 21, no. 2, pp. 267-305, 1996. DOI: 10.1006/jagm.1996.0046.
    Gives a fully dynamic single-source shortest-path algorithm (handling arbitrary mixes of edge insertions, deletions and weight changes) whose cost is bounded by the size of the change in output rather than the graph size. The standard theoretical baseline ("RR") for dynamic SSSP.

18. **D. Frigioni, A. Marchetti-Spaccamela, U. Nanni.** "Fully dynamic algorithms for maintaining shortest paths trees." Journal of Algorithms, vol. 34, no. 2, pp. 251-281, February 2000. DOI: 10.1006/jagm.1999.1048.
    Output-bounded fully dynamic algorithms for maintaining distances and the shortest-path tree under edge weight increases/decreases, with bounds depending on the number of affected vertices and a graph accessibility parameter. The other standard baseline ("FMN") in experimental dynamic-SPT studies.

19. **A. Atlas (Ed.), A. Zinin (Ed.).** "Basic Specification for IP Fast Reroute: Loop-Free Alternates." RFC 5286, September 2008. DOI: 10.17487/RFC5286. https://www.rfc-editor.org/rfc/rfc5286
    Defines precomputed backup next hops using simple distance inequalities on shortest-path distances (e.g. D(N,D) < D(N,S) + D(S,D)). Shows how extra SPF runs rooted at neighbours give sub-50 ms repair without waiting for convergence.

20. **P. Francois, C. Filsfils, J. Evans, O. Bonaventure.** "Achieving sub-second IGP convergence in large IP networks." ACM SIGCOMM Computer Communication Review, vol. 35, no. 3, July 2005. DOI: 10.1145/1070873.1070877. Pages: 35-44 per DBLP (one university listing gives 33-44 - *page range not fully consistent across sources*).
    Measures each component of link-state convergence on real routers (failure detection, flooding, SPF computation, RIB/FIB update) and shows that SPF time, especially with incremental SPF, is no longer the bottleneck. Key empirical source on how fast shortest-path recomputation is in practice.

21. **M. Shand, S. Bryant.** "IP Fast Reroute Framework." RFC 5714, January 2010. DOI: 10.17487/RFC5714.
    Framework document explaining why loss occurs during IGP convergence and classifying repair mechanisms (ECMP, LFA, tunnels). Useful context for the "fast convergence" subsection.

## Topic 3. Traffic engineering and weight optimisation

22. **B. Fortz, M. Thorup.** "Internet traffic engineering by optimizing OSPF weights." Proc. IEEE INFOCOM 2000, vol. 2, pp. 519-528, 2000. DOI: 10.1109/INFCOM.2000.832225.
    Shows that choosing OSPF link weights to minimise congestion is NP-hard, and gives a local-search heuristic that brings shortest-path (ECMP) routing within a few percent of optimal multi-commodity-flow routing on the AT&T backbone. The founding paper of IGP weight optimisation - every evaluation step is an all-pairs shortest-path computation.

23. **B. Fortz, J. Rexford, M. Thorup.** "Traffic engineering with traditional IP routing protocols." IEEE Communications Magazine, vol. 40, no. 10, pp. 118-124, October 2002. DOI: 10.1109/MCOM.2002.1039866.
    Accessible overview of how operators engineer traffic by tuning shortest-path link weights from topology and traffic-matrix measurements. Good survey citation for the TE subsection.

24. **C. Hopps.** "Analysis of an Equal-Cost Multi-Path Algorithm." RFC 2992, November 2000. DOI: 10.17487/RFC2992. https://www.rfc-editor.org/rfc/rfc2992
    Analyses hash-threshold selection among multiple equal-cost shortest paths and its disruption when the next-hop set changes. The standard reference for ECMP, i.e. using all shortest paths rather than one.

25. **C. Filsfils (Ed.), S. Previdi (Ed.), L. Ginsberg, B. Decraene, S. Litkowski, R. Shakir.** "Segment Routing Architecture." RFC 8402, July 2018. DOI: 10.17487/RFC8402. https://www.rfc-editor.org/rfc/rfc8402 (author set confirmed via Crossref; order as on the RFC.)
    Defines source routing by segment lists: a node segment means "follow the IGP shortest path (ECMP-aware) to that node". Arbitrary engineered paths are expressed as concatenations of shortest-path segments.

26. **C. Filsfils, N. K. Nainar, C. Pignataro, J. C. Cardona, P. Francois.** "The Segment Routing Architecture." Proc. IEEE GLOBECOM 2015, pp. 1-6, December 2015. DOI: 10.1109/GLOCOM.2015.7417124.
    Peer-reviewed description of segment routing with use cases (TE, fast reroute via TI-LFA). Complements RFC 8402 as an academic citation.

27. **D. O. Awduche.** "MPLS and traffic engineering in IP networks." IEEE Communications Magazine, vol. 37, no. 12, pp. 42-47, 1999. DOI: 10.1109/35.809383.
    Explains the limitations of pure shortest-path IGP routing for TE and introduces MPLS-TE with constraint-based routing (CSPF: prune links failing bandwidth/attribute constraints, then run Dijkstra).

28. **D. Katz, K. Kompella, D. Yeung.** "Traffic Engineering (TE) Extensions to OSPF Version 2." RFC 3630, September 2003. DOI: 10.17487/RFC3630.
    Specifies the TE link attributes (TE metric, unreserved bandwidth, admin group) flooded by OSPF to build the TE database on which CSPF runs. Normative basis for MPLS CSPF. (No single RFC standardises the CSPF algorithm itself.)

## Topic 4. QoS / constrained shortest path

29. **Z. Wang, J. Crowcroft.** "Quality-of-service routing for supporting multimedia applications." IEEE Journal on Selected Areas in Communications, vol. 14, no. 7, pp. 1228-1234, 1996. DOI: 10.1109/49.536364.
    Proves that finding a path subject to two or more additive/multiplicative constraints is NP-complete, and proposes shortest-widest path routing (bandwidth first, then delay) computable with modified Dijkstra/Bellman-Ford. The foundational QoS-routing paper.

30. **T. Korkmaz, M. Krunz.** "Multi-constrained optimal path selection." Proc. IEEE INFOCOM 2001, vol. 2, pp. 834-843, 2001. DOI: 10.1109/INFCOM.2001.916274.
    Proposes H_MCOP, a heuristic that runs Dijkstra twice (backward with a linear and forward with a nonlinear cost function) to find a feasible multi-constrained path that also minimises a primary cost.

31. **F. Kuipers, P. Van Mieghem, T. Korkmaz, M. Krunz.** "An overview of constraint-based path selection algorithms for QoS routing." IEEE Communications Magazine, vol. 40, no. 12, pp. 50-55, December 2002. DOI: 10.1109/MCOM.2002.1106159.
    Compact survey and comparison of MCP/RSP algorithms (Jaffe, TAMCRA/SAMCRA, H_MCOP, Chen-Nahrstedt, randomised, LARAC-type). Shows worst-case NP-hardness rarely bites on realistic topologies.

32. **A. Juttner, B. Szviatovszki, I. Mecs, Z. Rajko.** "Lagrange relaxation based method for the QoS routing problem." Proc. IEEE INFOCOM 2001, vol. 2, pp. 859-868, 2001. DOI: 10.1109/INFCOM.2001.916277. (Crossref spells the second author "Szviatovski".)
    Introduces LARAC for the delay-constrained least-cost path: repeated Dijkstra runs on the aggregated weight c + lambda*d with lambda updated by Lagrangian relaxation, giving a polynomial algorithm with a lower bound on optimality gap.

33. **R. Hassin.** "Approximation Schemes for the Restricted Shortest Path Problem." Mathematics of Operations Research, vol. 17, no. 1, pp. 36-42, February 1992. DOI: 10.1287/moor.17.1.36.
    First fully polynomial-time approximation schemes for the restricted (delay-constrained least-cost) shortest path problem via cost rounding/scaling and dynamic programming.

34. **D. H. Lorenz, D. Raz.** "A simple efficient approximation scheme for the restricted shortest path problem." Operations Research Letters, vol. 28, no. 5, pp. 213-219, June 2001. DOI: 10.1016/S0167-6377(01)00069-4.
    Improves and simplifies Hassin's FPTAS (complexity O(mn(log log n + 1/eps))) and is the usual modern citation for RSP approximation.

35. **E. Q. V. Martins.** "On a multicriteria shortest path problem." European Journal of Operational Research, vol. 16, no. 2, pp. 236-245, May 1984. DOI: 10.1016/0377-2217(84)90077-8.
    Label-setting generalisation of Dijkstra that computes the full set of Pareto-optimal (non-dominated) paths for multiple additive criteria. Basis of exact multi-objective shortest path methods.

36. **S. Chen, K. Nahrstedt.** "An overview of quality of service routing for next-generation high-speed networks: problems and solutions." IEEE Network, vol. 12, no. 6, pp. 64-79, 1998. DOI: 10.1109/65.752646.
    Widely cited taxonomy of QoS routing problems (link-/path-constrained and -optimisation, their compositions and complexity) and of source, distributed and hierarchical routing strategies.

## Topic 5. k-shortest and disjoint paths

37. **J. Y. Yen.** "Finding the K Shortest Loopless Paths in a Network." Management Science, vol. 17, no. 11, pp. 712-716, July 1971. DOI: 10.1287/mnsc.17.11.712.
    The classic deviation algorithm for k shortest simple paths, O(kn(m + n log n)) with Dijkstra as subroutine. Used in practice for k-shortest-path routing (e.g. candidate path sets in optical/SDN TE).

38. **D. Eppstein.** "Finding the k Shortest Paths." SIAM Journal on Computing, vol. 28, no. 2, pp. 652-673, 1998. DOI: 10.1137/S0097539795290477. (Conference version: FOCS 1994, pp. 154-165, DOI 10.1109/SFCS.1994.365697.)
    Finds the k shortest paths (loops allowed) in O(m + n log n + k) using an implicit heap-of-heaps representation of path deviations. Theoretical optimum against which Yen-type algorithms are compared.

39. **J. W. Suurballe.** "Disjoint paths in a network." Networks, vol. 4, no. 2, pp. 125-145, 1974. DOI: 10.1002/net.3230040204.
    Finds K node-disjoint paths of minimum total length via successive shortest-path computations on a transformed network. Foundation of survivable (protected) routing.

40. **J. W. Suurballe, R. E. Tarjan.** "A quick method for finding shortest pairs of disjoint paths." Networks, vol. 14, no. 2, pp. 325-336, 1984. DOI: 10.1002/net.3230140209.
    Computes minimum-total-weight pairs of edge-disjoint paths from one source to all destinations with essentially two Dijkstra runs using reduced costs. The standard algorithm for 1+1 protection path pairs.

41. **R. Bhandari.** *Survivable Networks: Algorithms for Diverse Routing.* Kluwer Academic Publishers, 1999 (Kluwer International Series in Engineering and Computer Science, vol. 477). ISBN 0-7923-8381-8 / 978-0-7923-8381-9.
    Monograph on disjoint-path algorithms for network survivability, including Bhandari's simpler alternative to Suurballe using a modified Dijkstra that tolerates negative arcs, and extensions to K disjoint paths and shared physical spans.

## Topic 6. SDN and modern networks

42. **N. McKeown, T. Anderson, H. Balakrishnan, G. Parulkar, L. Peterson, J. Rexford, S. Shenker, J. Turner.** "OpenFlow: enabling innovation in campus networks." ACM SIGCOMM Computer Communication Review, vol. 38, no. 2, pp. 69-74, March 2008. DOI: 10.1145/1355734.1355746.
    Introduces the OpenFlow switch abstraction that separates the control plane from forwarding. With it, path computation moves from distributed protocols to a central controller that can run any shortest-path algorithm on a global topology graph.

43. **D. Kreutz, F. M. V. Ramos, P. E. Verissimo, C. E. Rothenberg, S. Azodolmolky, S. Uhlig.** "Software-Defined Networking: A Comprehensive Survey." Proceedings of the IEEE, vol. 103, no. 1, pp. 14-76, January 2015. DOI: 10.1109/JPROC.2014.2371999.
    The reference survey of SDN architecture, controllers, and network applications including routing and traffic engineering. Use for definitions and architecture background.

44. **S. Jain, A. Kumar, S. Mandal, J. Ong, L. Poutievski, A. Singh, S. Venkata, J. Wanderer, J. Zhou, M. Zhu, J. Zolla, U. Holzle, S. Stuart, A. Vahdat.** "B4: experience with a globally-deployed software defined WAN." Proc. ACM SIGCOMM 2013, pp. 3-14, August 2013. DOI: 10.1145/2486001.2486019.
    Google's inter-datacenter SDN WAN: centralised TE splits traffic over tunnels chosen greedily from shortest/k-shortest paths, coexisting with IS-IS shortest-path routing as fallback. Shows the industrial move from pure SPF to centrally computed multipath.

45. **M. Al-Fares, A. Loukissas, A. Vahdat.** "A scalable, commodity data center network architecture." Proc. ACM SIGCOMM 2008, pp. 63-74, August 2008. DOI: 10.1145/1402958.1402967.
    Introduces the k-ary fat-tree data-centre topology, which has many equal-cost shortest paths between hosts and therefore needs ECMP-style or two-level routing rather than a single shortest path. A natural test topology for experiments.

46. **Y. Zhang, M. Chen.** "Performance evaluation of Software-Defined Network (SDN) controllers using Dijkstra's algorithm." Wireless Networks, vol. 28, no. 8, pp. 3787-3800, 2022. DOI: 10.1007/s11276-022-03044-3.
    Implements Dijkstra shortest-path routing on POX and Ryu controllers in Mininet and compares QoS metrics. An example of the recent "shortest path in SDN controller" evaluation literature; quality of such studies varies, so cite as an example rather than an authority.

47. **L. Zhu, M. M. Karim, K. Sharif, C. Xu, F. Li, X. Du, M. Guizani.** "SDN Controllers: A Comprehensive Analysis and Performance Evaluation Study." ACM Computing Surveys, vol. 53, no. 6, pp. 1-40, December 2020. DOI: 10.1145/3421764.
    Systematic comparison of SDN controllers (ONOS, OpenDaylight, Ryu, Floodlight, POX and others) and of the benchmarking methodology. Context for choosing a controller platform and for how path computation latency is evaluated.

48. **C. Perkins, E. Belding-Royer, S. Das.** "Ad hoc On-Demand Distance Vector (AODV) Routing." RFC 3561 (Experimental), July 2003. DOI: 10.17487/RFC3561. https://www.rfc-editor.org/rfc/rfc3561
    Reactive distance-vector routing for mobile ad hoc networks: routes are discovered on demand by flooding RREQs, with destination sequence numbers guaranteeing loop freedom. Shows shortest-path (hop-count) routing under mobility constraints.

49. **T. Clausen (Ed.), P. Jacquet (Ed.).** "Optimized Link State Routing Protocol (OLSR)." RFC 3626 (Experimental), October 2003. DOI: 10.17487/RFC3626. https://www.rfc-editor.org/rfc/rfc3626
    Proactive link-state routing for MANETs; multipoint relays reduce flooding, and each node runs a shortest-path computation on the partial topology it learns.

50. **C. E. Perkins, P. Bhagwat.** "Highly dynamic Destination-Sequenced Distance-Vector routing (DSDV) for mobile computers." Proc. ACM SIGCOMM '94, pp. 234-244, 1994. DOI: 10.1145/190314.190336 (CCR vol. 24, no. 4: 10.1145/190809.190336).
    Adds destination sequence numbers to distributed Bellman-Ford to eliminate routing loops and count-to-infinity in mobile networks. Direct bridge between Topic 1 theory and wireless routing.

51. **M. Handley.** "Delay is Not an Option: Low Latency Routing in Space." Proc. 17th ACM Workshop on Hot Topics in Networks (HotNets '18), pp. 85-91, November 2018. DOI: 10.1145/3286062.3286075.
    Simulates the Starlink LEO constellation with laser inter-satellite links and runs Dijkstra on the time-varying topology, showing lower latency than terrestrial fibre over long distances. A key modern example of shortest paths on a predictable dynamic graph.

52. **X. Cao, Y. Li, X. Xiong, J. Wang.** "Dynamic Routings in Satellite Networks: An Overview." Sensors, vol. 22, no. 12, article 4552, June 2022. DOI: 10.3390/s22124552.
    Survey of routing for LEO/multi-layer satellite networks (virtual topology/snapshot methods, virtual node, distributed and AI-based routing). Most surveyed schemes reduce to shortest-path computation on time-expanded or snapshot graphs.

53. **J. A. Boyan, M. L. Littman.** "Packet Routing in Dynamically Changing Networks: A Reinforcement Learning Approach." Advances in Neural Information Processing Systems 6 (NIPS 1993), pp. 671-678. No DOI. https://proceedings.neurips.cc/paper/1993/hash/4ea06fbc83cdd0a06020c35d50e1e89a-Abstract.html
    Introduces Q-routing: each node learns estimated delivery times per neighbour with Q-learning (an online, asynchronous relative of distributed Bellman-Ford). Under high load it outperforms static shortest-path routing; the origin of RL-based routing.

54. **Y. Xiao, J. Liu, J. Wu, N. Ansari.** "Leveraging Deep Reinforcement Learning for Traffic Engineering: A Survey." IEEE Communications Surveys & Tutorials, vol. 23, no. 4, pp. 2064-2097, 2021. DOI: 10.1109/COMST.2021.3102580.
    Survey of DRL for routing and traffic engineering (routing optimisation, congestion control, resource management), with comparison against shortest-path/ECMP baselines. The recommended recent DRL-routing survey citation.

## Topic 7. Network science background

55. **M. Newman.** *Networks*, 2nd ed. Oxford: Oxford University Press, 2018. ISBN 978-0-19-880509-0. (Online edition DOI: unverified.)
    Graduate text on network science: shortest-path (BFS/Dijkstra) algorithms, diameter and average path length, small-world and scale-free models, centrality measures based on shortest paths (closeness, betweenness).

56. **A.-L. Barabasi (with M. Posfai).** *Network Science.* Cambridge: Cambridge University Press, 2016. ISBN 978-1-107-07626-6.
    Textbook covering random networks, the scale-free property, the Barabasi-Albert model and the small/ultra-small-world behaviour of path lengths. Useful for justifying the synthetic topologies used in experiments.

57. **D. J. Watts, S. H. Strogatz.** "Collective dynamics of 'small-world' networks." Nature, vol. 393, no. 6684, pp. 440-442, June 1998. DOI: 10.1038/30918.
    Shows that a few random shortcuts in a regular lattice collapse the characteristic path length while clustering stays high. Explains why real networks have short shortest paths, and provides a standard generator for test graphs.

58. **A.-L. Barabasi, R. Albert.** "Emergence of Scaling in Random Networks." Science, vol. 286, no. 5439, pp. 509-512, October 1999. DOI: 10.1126/science.286.5439.509.
    Introduces growth with preferential attachment producing power-law degree distributions. BA graphs are a standard benchmark family whose hubs strongly affect shortest-path algorithm behaviour.

59. **M. Faloutsos, P. Faloutsos, C. Faloutsos.** "On power-law relationships of the Internet topology." Proc. ACM SIGCOMM '99; ACM SIGCOMM Computer Communication Review, vol. 29, no. 4, pp. 251-262, August 1999. DOI: 10.1145/316194.316229.
    Empirical power laws in Internet AS- and router-level graphs, including the hop-plot (number of node pairs within h hops). Motivates realistic topology generators for evaluating routing algorithms.

### Extra verified references (bibliographic data confirmed via Crossref; no summary)

- E. W. Dijkstra, "A note on two problems in connexion with graphs," Numerische Mathematik 1(1):269-271, 1959. DOI 10.1007/BF01386390.
- P. Francois, O. Bonaventure, "Avoiding Transient Loops During the Convergence of Link-State Routing Protocols," IEEE/ACM ToN 15(6):1280-1292, 2007. DOI 10.1109/TNET.2007.902686.
- O. Bonaventure, C. Filsfils, P. Francois, "Achieving Sub-50 Milliseconds Recovery Upon BGP Peering Link Failures," IEEE/ACM ToN 15(5):1123-1135, 2007. DOI 10.1109/TNET.2007.906045.
- B. Fortz, M. Thorup, "Optimizing OSPF/IS-IS weights in a changing world," IEEE JSAC 20(4):756-767, 2002. DOI 10.1109/JSAC.2002.1003042.
- B. Fortz, M. Thorup, "Increasing Internet Capacity Using Local Search," Computational Optimization and Applications 29(1):13-48, 2004. DOI 10.1023/B:COAP.0000039487.35027.02.
- M. Chiesa, G. Kindler, M. Schapira, "Traffic Engineering With Equal-Cost-MultiPath: An Algorithmic Perspective," IEEE/ACM ToN 25(2):779-792, 2017. DOI 10.1109/TNET.2016.2614247.
- X. Xiao, A. Hannan, B. Bailey, L. M. Ni, "Traffic engineering with MPLS in the Internet," IEEE Network 14(2):28-33, 2000. DOI 10.1109/65.826369.
- D. Awduche, L. Berger, D. Gan, T. Li, V. Srinivasan, G. Swallow, "RSVP-TE: Extensions to RSVP for LSP Tunnels," RFC 3209, Dec. 2001. DOI 10.17487/RFC3209.
- A. Farrel, J.-P. Vasseur, J. Ash, "A Path Computation Element (PCE)-Based Architecture," RFC 4655, Aug. 2006. DOI 10.17487/RFC4655.
- P. L. Ventre, S. Salsano, M. Polverini, A. Cianfrani, A. Abdelsalam, C. Filsfils, P. Camarillo, F. Clad, "Segment Routing: A Comprehensive Survey of Research Activities, Standardization Efforts, and Implementation Results," IEEE Commun. Surveys & Tutorials 23(1):182-221, 2021. DOI 10.1109/COMST.2020.3036826.
- R. G. Garroppo, S. Giordano, L. Tavanti, "A survey on multi-constrained optimal path computation: Exact and approximate algorithms," Computer Networks 54(17):3081-3107, 2010. DOI 10.1016/j.comnet.2010.05.017.
- F. Kuipers, T. Korkmaz, M. Krunz, P. Van Mieghem, "Performance evaluation of constraint-based path selection algorithms," IEEE Network 18(5):16-23, 2004. DOI 10.1109/MNET.2004.1337731.
- P. Berde et al. (11 authors: Berde, Gerola, Hart, Higuchi, Kobayashi, Koide, Lantz, O'Connor, Radoslavov, Snow, Parulkar), "ONOS: towards an open, distributed SDN OS," Proc. HotSDN '14, pp. 1-6, 2014. DOI 10.1145/2620728.2620744.
- J. Medved, R. Varga, A. Tkacik, K. Gray, "OpenDaylight: Towards a Model-Driven SDN Controller architecture," Proc. IEEE WoWMoM 2014, pp. 1-6. DOI 10.1109/WoWMoM.2014.6918985.
- J.-R. Jiang, W. Yahya (Crossref: "Yahya Widhi"), M. T. Ananta, "Load Balancing and Multicasting Using the Extended Dijkstra's Algorithm in Software Defined Networking," in Frontiers in Artificial Intelligence and Applications (IOS Press), 2015. DOI 10.3233/978-1-61499-484-8-2123. Volume/pages: unverified.
- I. F. Akyildiz, A. Lee, P. Wang, M. Luo, W. Chou, "A roadmap for traffic engineering in SDN-OpenFlow networks," Computer Networks 71:1-30, 2014. DOI 10.1016/j.comnet.2014.06.002.
- A. Singh et al., "Jupiter Rising: A Decade of Clos Topologies and Centralized Control in Google's Datacenter Network," Proc. ACM SIGCOMM 2015, pp. 183-197. DOI 10.1145/2785956.2787508.
- C.-Y. Hong, S. Kandula, R. Mahajan, M. Zhang, V. Gill, M. Nanduri, R. Wattenhofer, "Achieving high utilization with software-driven WAN," Proc. ACM SIGCOMM 2013, pp. 15-26. DOI 10.1145/2486001.2486012.
- C. E. Perkins, E. M. Royer, "Ad-hoc on-demand distance vector routing," Proc. WMCSA '99, pp. 90-100, 1999. DOI 10.1109/MCSA.1999.749281.
- D. Bhattacherjee, A. Singla, "Network topology design at 27,000 km/hour," Proc. ACM CoNEXT 2019, pp. 341-354. DOI 10.1145/3359989.3365407.
- C. Westphal, L. Han, R. Li, "LEO satellite networking relaunched: Survey and current research challenges," ITU Journal on Future and Evolving Technologies 4(4):711-744, 2023. DOI 10.52953/LWXC1928.
- E. Ekici, I. F. Akyildiz, M. D. Bender, "A distributed routing algorithm for datagram traffic in LEO satellite networks," IEEE/ACM ToN 9(2):137-147, 2001. DOI 10.1109/90.917071.
- M. Werner, "A dynamic routing concept for ATM-based satellite personal communication networks," IEEE JSAC 15(8):1636-1648, 1997. DOI 10.1109/49.634801.
- Z. Mammeri, "Reinforcement Learning Based Routing in Networks: Review and Classification of Approaches," IEEE Access 7:55916-55950, 2019. DOI 10.1109/ACCESS.2019.2913776.
- N. C. Luong, D. T. Hoang, S. Gong, D. Niyato, P. Wang, Y.-C. Liang, D. I. Kim, "Applications of Deep Reinforcement Learning in Communications and Networking: A Survey," IEEE Commun. Surveys & Tutorials 21(4):3133-3174, 2019. DOI 10.1109/COMST.2019.2916583.
- P. Almasan, J. Suarez-Varela, K. Rusek, P. Barlet-Ros, A. Cabellos-Aparicio, "Deep reinforcement learning meets graph neural networks: Exploring a routing optimization use case," Computer Communications 196:184-194, 2022. DOI 10.1016/j.comcom.2022.09.029.
- A. Valadarsky, M. Schapira, D. Shahaf, A. Tamar, "Learning to Route," Proc. HotNets 2017, pp. 185-191. DOI 10.1145/3152434.3152441.
- R. Albert, A.-L. Barabasi, "Statistical mechanics of complex networks," Reviews of Modern Physics 74(1):47-97, 2002. DOI 10.1103/RevModPhys.74.47.
- R. Albert, H. Jeong, A.-L. Barabasi, "Diameter of the World-Wide Web," Nature 401(6749):130-131, 1999. DOI 10.1038/43601.
- M. E. J. Newman, "The Structure and Function of Complex Networks," SIAM Review 45(2):167-256, 2003. DOI 10.1137/S003614450342480.
- J. Kleinberg, "The small-world phenomenon: an algorithmic perspective," Proc. 32nd ACM STOC, pp. 163-170, 2000. DOI 10.1145/335305.335325.

### Requested items that could NOT be fully verified

- **ISO/IEC 10589 (IS-IS)**: not looked up; cite from the ISO catalogue directly.
- **"McQuillan iSPF"**: no separate paper found; the incremental SPF idea is described inside McQuillan, Richer, Rosen 1980 (entry 6) and in McQuillan's BBN reports (not verified).
- **MPLS CSPF**: there is no single canonical paper/RFC for the CSPF algorithm; entries 27, 28 and RFC 3209 are the usual citations.
- **Dijkstra variants specifically in ONOS / OpenDaylight**: I found no well-indexed peer-reviewed paper that benchmarks the controllers' internal path computation specifically; Zhang & Chen 2022 (POX/Ryu), Jiang et al. 2015 and the Zhu et al. 2020 survey are the verified substitutes. A 2019 Indonesian-language comparison of Dijkstra/Bellman-Ford/Floyd-Warshall on Ryu and a JUCS 2022 Floodlight paper (DOI 10.3897/jucs.80625) surfaced in search but were not checked in detail.
- **Bhandari's book online DOI, Newman's book DOI**: unverified (ISBNs confirmed).

---
