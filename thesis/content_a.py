"""Thesis content, part A: front matter, introduction, chapters 1 and 2."""

AST = "\u2217"  # asterisk used in "A*", kept apart from the *italic* markup


def H1(text, label=None):
    return ("h1", dict(text=text, label=label))


def H1s(text):
    return ("h1*", dict(text=text))


def H2(text, label=None):
    return ("h2", dict(text=text, label=label))


def H3(text, label=None):
    return ("h3", dict(text=text, label=label))


def P(text, **kw):
    return ("p", dict(text=" ".join(text.split()), **kw))


def UL(*items):
    return ("ul", dict(items=[" ".join(i.split()) for i in items]))


def OL(*items):
    return ("ol", dict(items=[" ".join(i.split()) for i in items]))


def EQ(text, label=None):
    return ("eq", dict(text=text, label=label))


def FIG(label, file, caption, width=16):
    return ("fig", dict(label=label, file=file, caption=" ".join(caption.split()), width=width))


def TAB(label, caption, header, rows, **kw):
    return ("table", dict(label=label, caption=" ".join(caption.split()), header=header, rows=rows, **kw))


def ALG(label, caption, lines):
    return ("alg", dict(label=label, caption=caption, lines=lines))


TITLE = "Development and analysis of algorithms for finding shortest paths in network systems"


def front_matter():
    return [
        ("titlepage", dict(lines=[
            ("Ministry of Science and Higher Education of the Republic of Kazakhstan", 12, False, 0),
            ("Astana IT University", 14, True, 6),
            ("[School / Department \u2013 fill in]", 12, False, 6),
            ("DIPLOMA THESIS", 16, True, 110),
            (TITLE, 16, True, 18),
            ("Educational program: [code and name \u2013 fill in]", 12, False, 30),
            ("Students: [Full name 1], [Full name 2], [Full name 3]", 12, False, 70),
            ("Group: [group \u2013 fill in]", 12, False, 4),
            ("Supervisor: Nurlan Ismailov, [academic degree, position \u2013 fill in]", 12, False, 4),
            ("Astana, 2027", 12, False, 190),
        ])),
        H1s("Abstract"),
        P("""The shortest path problem is the computational core of routing in network systems: link-state protocols such as
        OSPF and IS-IS, software-defined network controllers and navigation services all repeatedly compute shortest paths
        on graphs that range from hundreds to millions of vertices. The aim of this thesis is to develop a unified
        experimental framework of shortest path algorithms and to determine, by analysis and controlled experiment, which
        algorithms should be used for which class of network and which type of query."""),
        P("""The work covers three problem settings. For the single-source problem ten algorithm variants were implemented in
        C++17: Dijkstra's algorithm with six priority queues (binary, 4-ary and 8-ary heaps, pairing heap, lazy binary heap,
        radix heap), Dial's bucket algorithm, the Bellman-Ford algorithm and two queue-based label-correcting methods. For
        point-to-point queries the thesis implements bidirectional search, A""" + AST + """ search, the landmark-based ALT
        algorithm and contraction hierarchies. For networks whose link costs change, an incremental algorithm that repairs
        the shortest path tree after a link failure, recovery or cost change was implemented, its correctness was proved for cost increases and decreases, and its expected cost was characterised exactly.
        All implementations are cross-validated against each other on 24,960 randomised checks."""),
        "ABSTRACT_RESULTS",  # replaced by a paragraph with measured numbers in build.py
        P("""The results are summarised as practical recommendations for choosing a shortest path algorithm in a network
        system. The framework, the measurement scripts and all raw data are provided so that every number in the thesis
        can be reproduced."""),
        P("""**Keywords:** shortest path, Dijkstra's algorithm, priority queue, contraction hierarchies, ALT, dynamic shortest
        path tree, link-state routing, algorithm engineering.""", indent=False),
        H1s("Table of contents"),
        ("toc",),
    ]


def introduction():
    return [
        H1s("Introduction"),
        P("""**Relevance of the topic.** A network system -- a computer network, a transport network, a power grid -- is
        naturally modelled as a weighted graph, and the most frequent question asked about such a graph is how to get from
        one vertex to another at minimum cost. Interior gateway protocols of the Internet are built directly on this
        question: every OSPF and IS-IS router stores the topology of its area and runs Dijkstra's algorithm to obtain its
        routing table [@moy1998;@callon1990], while distance-vector protocols such as RIP execute a distributed form of
        the Bellman-Ford algorithm [@malkin1998]. The same computation is performed by the controller of a
        software-defined network for every flow it installs [@kreutz2015] and by route planning services that answer
        queries on continental road networks in microseconds [@bast2016]."""),
        P("""Although the problem is almost seventy years old [@schrijver2012], it remains an active research area. In 2025
        Duan et al. presented the first algorithm that is asymptotically faster than Dijkstra's algorithm on sparse
        directed graphs [@duan2025], and in 2024 Haeupler et al. proved in what precise sense Dijkstra's algorithm is
        nevertheless optimal [@haeupler2024]. At the same time the gap between asymptotic analysis and measured
        performance is wide: independent implementations of the new algorithm are several times slower than a heap-based
        Dijkstra on graphs with millions of vertices [@castro2025;@valko2025], and experimental studies have repeatedly
        shown that simple, cache-friendly data structures outperform theoretically superior ones [@cherkassky1996;@larkin2014].
        For an engineer who must choose an algorithm for a concrete network system, the asymptotic bound alone is
        therefore not a sufficient guide. This motivates a study that combines theoretical analysis with reproducible
        measurement on networks of different structure."""),
        P("""**Aim of the thesis.** To develop a unified, verified implementation of classical and modern shortest path
        algorithms and, on its basis, to analyse their efficiency on real and synthetic network topologies in three
        settings: single-source computation, point-to-point queries with preprocessing, and maintenance of the shortest
        path tree when the network changes."""),
        P("""**Objectives.** To achieve the aim, the following tasks were set:"""),
        OL("to review the theory of shortest path algorithms, from the classical methods to the results of 2022-2026, and their use in routing protocols;",
           "to design and implement an experimental framework containing the algorithms under study in one code base with common data structures and operation counters;",
           "to implement an incremental algorithm for repairing a shortest path tree after a change of a link cost, to prove its correctness and to characterise its expected cost;",
           "to verify all implementations by mutual cross-checking on randomised inputs;",
           "to carry out computational experiments on real road networks and on synthetic topologies that model communication networks, and to analyse how the structure of the network, the range of the weights and the size of the network affect each algorithm;",
           "to formulate practical recommendations for selecting an algorithm for a given network system."),
        P("""**Object and subject of research.** The object of research is the process of computing shortest paths in
        network systems represented by weighted graphs. The subject of research is the set of algorithms and data
        structures for this computation and the dependence of their running time, memory and search space on the properties
        of the network."""),
        P("""**Research hypotheses.** (H1) For networks with non-negative integer link costs the choice of the priority
        queue changes the running time of Dijkstra's algorithm by a factor comparable to the difference between algorithm
        families, and the ranking of the queues depends on the structure of the network. (H2) The benefit of
        preprocessing-based point-to-point techniques is determined by the structure of the network: it reaches orders of
        magnitude on road-like networks but is not transferable to small-world topologies. (H3) After a change of a single
        link, repairing the shortest path tree requires the examination of only a small fraction of the network on
        average and is therefore substantially faster than recomputation."""),
        P("""**Research methods.** The thesis follows the methodology of algorithm engineering -- the cycle of design,
        analysis, implementation and experiment [@sanders2009] -- and the established rules of experimental analysis of
        algorithms [@johnson2002;@mcgeoch2012]: asymptotic analysis in the word-RAM and comparison models, proofs of
        correctness, implementation in C++17, measurement of wall-clock time together with machine-independent operation
        counts, and statistical summarisation over repeated randomised runs."""),
        P("""**Scientific novelty and practical value.** The thesis does not claim a new asymptotic bound. Its contribution
        is (i) a compact open framework in which ten single-source algorithms, five point-to-point techniques and a dynamic
        shortest path tree share the same graph representation and are validated against each other; (ii) an experimental
        comparison that places the benchmark road networks of the 9th DIMACS Implementation Challenge [@demetrescu2009]
        next to synthetic models and measured topologies of communication networks under identical conditions, including
        the observation that contraction hierarchies, as implemented here, become impractical on random and scale-free
        topologies; (iii) for the subtree-repair scheme of incremental routing, a complete proof of correctness, an
        exact characterisation of the expected size of the repaired region and its measurement on every tree link; and
        (iv) a decision table that can be used directly when designing the routing component of a network system."""),
        P("""**Structure of the thesis.** The thesis consists of an introduction, three chapters, a conclusion, a list of
        references and appendices. Chapter 1 gives the formal statement of the problem and reviews the literature.
        Chapter 2 describes the developed framework, the algorithms, the proof of correctness of the dynamic algorithm and
        the experimental methodology. Chapter 3 presents and discusses the results of the experiments. The conclusion
        summarises the findings, the limitations and the directions of further work."""),
    ]


def chapter1():
    return [
        H1("Theoretical background and state of the art", "ch:theory"),
        H2("Formal statement of the problem", "sec:problem"),
        P("""A network is modelled as a directed graph $G = (V, E)$ with $n = |V|$ vertices (routers, junctions) and
        $m = |E|$ arcs (links, road segments) and a weight function $w: E \\to \\mathbb{Z}_{\\ge 0}$ that assigns to
        every arc a non-negative integer cost such as an OSPF metric, a delay or a length. An undirected network is the
        special case in which every link is represented by two opposite arcs of equal weight. The length of a path is the
        sum of the weights of its arcs, and the distance $\\delta(s, v)$ is the minimum length of a path from $s$ to $v$
        ($\\infty$ if no path exists). The thesis considers three problems:"""),
        UL("*single-source shortest paths* (SSSP): given a source $s$, compute $\\delta(s, v)$ for all $v \\in V$ together with a shortest path tree;",
           "*point-to-point shortest path* (P2P): given $s$ and $t$, compute $\\delta(s, t)$; a preprocessing phase that builds auxiliary data is allowed;",
           "*dynamic shortest path tree*: maintain the solution of SSSP for a fixed source while the weights of individual arcs change."),
        P("""All algorithms considered here maintain tentative distance labels $d(v) \\ge \\delta(s, v)$ and are built from
        one elementary operation, the *relaxation* of an arc $(u, v)$: if $d(u) + w(u, v) < d(v)$, then $d(v)$ is set to
        $d(u) + w(u, v)$ and $u$ becomes the parent of $v$. Labels that satisfy $d(s) = 0$ and are attained by real paths
        equal the distances exactly when no arc can be relaxed any more [@clrs2022;@ahuja1993]:"""),
        EQ("d(v) \\le d(u) + w(u, v) \\quad \\text{for all } (u, v) \\in E.", "eq:optimality"),
        P("""Algorithms differ only in the order in which arcs are relaxed. *Label-setting* algorithms choose an order in
        which every vertex is scanned once; *label-correcting* algorithms may scan a vertex several times."""),
        H2("Classical single-source algorithms and priority queues", "sec:classical"),
        P("""The label-correcting approach goes back to Ford [@ford1956], Bellman [@bellman1958] and Moore [@moore1959].
        The Bellman-Ford algorithm relaxes all arcs in rounds; after round $k$ all shortest paths with at most $k$ arcs
        are found, hence at most $n - 1$ rounds and $O(nm)$ time are needed. It tolerates negative weights and, because
        a round uses only local information, it can be executed as a distributed protocol. Moore's variant keeps the
        vertices whose label has changed in a first-in first-out queue; this method, popularly known as SPFA, has the
        same worst-case bound but usually performs far fewer relaxations. Further heuristics modify the queue discipline:
        Pape's deque rule [@pape1974] and the small-label-first (SLF) rule of Bertsekas [@bertsekas1993], which inserts a
        vertex at the front of the queue when its label is smaller than the label of the current front vertex."""),
        P("""Dijkstra's algorithm [@dijkstra1959] is the basic label-setting method for non-negative weights: it repeatedly
        selects the unscanned vertex with the smallest label and relaxes its outgoing arcs. The selected label is final,
        so every vertex is scanned once and every arc is relaxed once. The running time is determined by the priority
        queue that stores the labelled vertices, which must support $n$ *insert*, $n$ *delete-min* and up to $m$
        *decrease-key* operations. Table {ref:tab:complexity} lists the bounds for the structures that are relevant to
        this work. The binary heap [@williams1964] and its $d$-ary generalisation [@johnson1975] give
        $O((n + m) \\log n)$; the Fibonacci heap of Fredman and Tarjan [@fredman1987] achieves $O(m + n \\log n)$, which
        is optimal in the comparison model for any algorithm that outputs the vertices in sorted order of distance; the pairing heap
        [@fredman1986] was proposed as its practical counterpart. When the weights are integers bounded by $C$, sorting
        can be avoided: Dial's implementation [@dial1969] stores vertices in an array of $C + 1$ buckets, and the radix
        heap of Ahuja et al. [@ahuja1990] needs only $O(\\log C)$ buckets. Thorup showed that on the word RAM the
        undirected problem with integer weights can even be solved in linear time [@thorup1999] and the directed one in
        $O(m + n \\log \\log n)$ [@thorup2004], although these algorithms are considered impractical."""),
        TAB("tab:complexity", "Worst-case running time of single-source shortest path algorithms (non-negative weights unless stated)",
            ["Algorithm / priority queue", "Running time", "Source"],
            [["Bellman-Ford (negative weights allowed)", "$O(nm)$", "[@bellman1958;@ford1956]"],
             ["Dijkstra, unsorted array", "$O(n^2)$", "[@dijkstra1959]"],
             ["Dijkstra, binary heap", "$O((n + m) \\log n)$", "[@williams1964]"],
             ["Dijkstra, $d$-ary heap", "$O((nd + m) \\log_d n)$", "[@johnson1975]"],
             ["Dijkstra, Fibonacci heap", "$O(m + n \\log n)$", "[@fredman1987]"],
             ["Dial, $C + 1$ buckets (integer weights $\\le C$)", "$O(m + nC)$", "[@dial1969]"],
             ["Dijkstra, one-level radix heap", "$O(m + n \\log C)$", "[@ahuja1990]"],
             ["Thorup, undirected, integer weights", "$O(m)$", "[@thorup1999]"],
             ["Thorup, directed, integer weights", "$O(m + n \\log \\log n)$", "[@thorup2004]"],
             ["Duan et al., directed, real weights", "$O(m \\log^{2/3} n)$", "[@duan2025]"]],
            widths=[7.5, 5.0, 3.5]),
        P("""For all pairs of vertices the Floyd-Warshall algorithm [@floyd1962] runs in $\\Theta(n^3)$ time, and
        Johnson's algorithm [@johnson1977] reduces the problem to $n$ runs of Dijkstra's algorithm after one run of
        Bellman-Ford; on the sparse graphs typical of network systems the latter is preferable."""),
        P("""Experimental work has shown that these bounds predict practical performance poorly. The classical study of
        Cherkassky, Goldberg and Radzik [@cherkassky1996] compared a large collection of codes and found that no algorithm dominates
        on all graph families, that bucket-based implementations of Dijkstra's algorithm are the most robust and that
        label-correcting methods are fast on some inputs and catastrophically slow on others. Zhan and Noon
        [@zhan1998] repeated the comparison on real road networks. Larkin, Sen and Tarjan [@larkin2014] measured more
        than a dozen priority queues and concluded that running time correlates with the number of cache misses rather
        than with amortised bounds, so that implicit $d$-ary heaps and pairing heaps beat Fibonacci heaps and their
        descendants. These observations motivate hypothesis H1."""),
        H2("Recent theoretical progress", "sec:recent"),
        P("""For decades the bound $O(m + n \\log n)$ was believed to be the end of the story for real-weighted graphs
        because Dijkstra's algorithm sorts the vertices by distance. Duan, Mao, Shu and Yin first broke this "sorting
        barrier" for undirected graphs with a randomised algorithm [@duan2023], and in 2025 Duan et al. gave a
        deterministic $O(m \\log^{2/3} n)$ algorithm for directed graphs in the comparison-addition model [@duan2025];
        the bound has since been improved further [@duan2026]. The algorithm combines Dijkstra-like and
        Bellman-Ford-like steps in a recursive procedure that reduces the size of the frontier and thereby avoids
        maintaining a total order. Complementing this result, Haeupler et al. proved that Dijkstra's algorithm with a
        heap possessing the working-set property is *universally optimal* for the problem of ordering the vertices by
        distance [@haeupler2024]. For graphs with negative weights, where Bellman-Ford's $O(nm)$ had stood since the
        1950s, Bernstein, Nanongkai and Wulff-Nilsen obtained a near-linear randomised algorithm for integer weights
        [@bernstein2025] and Fineman the first improvement for real weights [@fineman2024]."""),
        P("""The practical impact of these results is so far limited. Castro et al. implemented the algorithm of
        [@duan2025] and report that Dijkstra's algorithm remains three to four times faster on random
        graphs, grids and road networks with up to ten million vertices [@castro2025]; Valko et al. reached the same
        conclusion on payment-channel network topologies [@valko2025]. For this reason the experimental part of this
        thesis concentrates on the algorithms that are competitive in practice and treats the new algorithm as
        theoretical context. A second direction that is outside the scope of the experiments is parallel computation,
        where the $\\Delta$-stepping algorithm of Meyer and Sanders [@meyer2003] and its recent refinements
        [@dong2021] interpolate between Dijkstra's algorithm and Bellman-Ford."""),
        H2("Point-to-point queries and speed-up techniques", "sec:speedup"),
        P("""When only the distance between two vertices is needed, Dijkstra's algorithm can stop as soon as the target is
        scanned, but it still explores a ball around the source. Three ideas reduce this search space. *Bidirectional
        search* [@nicholson1966] grows one ball from the source and one from the target (on the reversed graph) and
        stops when the sum of the two queue minima reaches the length of the best path found. *Goal-directed search*,
        introduced as A""" + AST + """ by Hart, Nilsson and Raphael [@hart1968], adds to every label a lower bound
        $\\pi(v)$ on the remaining distance to the target; if the bound is *consistent*, that is
        $\\pi(u) \\le w(u, v) + \\pi(v)$ for every arc, the algorithm is equivalent to Dijkstra's algorithm on reduced
        weights and remains exact. Goldberg and Harrelson [@goldberg2005] showed how to obtain strong bounds without
        coordinates: distances to a small set of *landmarks* are precomputed, and the triangle inequality yields the
        bound (the ALT algorithm). *Hierarchical techniques* exploit the fact that far-reaching shortest paths use a
        small subnetwork of important links: reach-based pruning [@gutman2004], highway hierarchies [@sanders2005],
        and contraction hierarchies (CH) [@geisberger2008;@geisberger2012], which order the vertices by importance and
        insert shortcut arcs so that a query only has to move "upwards". Transit node routing [@bast2007] and hub
        labelling [@abraham2011] replace the search by table look-ups, and customizable variants [@delling2017;@dibbelt2016]
        separate the topology-dependent preprocessing from the weight-dependent one so that changing weights can be
        absorbed within seconds."""),
        P("""Table {ref:tab:survey} reproduces representative figures from the survey of Bast et al. [@bast2016] for the
        road network of Western Europe (18 million vertices). They show the characteristic trade-off between
        preprocessing effort, memory and query time, with speed-ups of three to six orders of magnitude over Dijkstra's
        algorithm. Abraham et al. explained this success theoretically by introducing the *highway dimension* of a
        network and proving that CH, transit nodes and hub labels are efficient when it is small [@abraham2016]. Road
        networks appear to have this property; for social and web graphs other methods, such as pruned landmark
        labelling [@akiba2013], were developed, and it is known that the performance of route planning techniques
        degrades on networks without a hierarchy [@sommer2014;@wu2012]. How far this applies to models of communication
        networks is the question behind hypothesis H2."""),
        TAB("tab:survey", "Speed-up techniques on the road network of Western Europe (18.0 million vertices, 42.5 million arcs), as reported in [@bast2016]",
            ["Technique", "Space, GiB", "Preprocessing, h:min", "Query time, \u00b5s"],
            [["Dijkstra", "0.4", "\u2013", "2,195,080"], ["Bidirectional Dijkstra", "0.4", "\u2013", "1,205,660"],
             ["Customizable route planning", "0.9", "1:00", "1,650"], ["Contraction hierarchies", "0.4", "0:05", "110"],
             ["Transit node routing", "2.5", "0:22", "2.09"], ["Hub labelling", "18.8", "0:37", "0.56"]],
            widths=[6.0, 2.6, 4.0, 3.4]),
        H2("Shortest paths in communication networks", "sec:networks"),
        P("""Routing protocols apply the algorithms above under constraints that differ from those of route planning.
        *Distance-vector* protocols such as RIP [@malkin1998] run the Bellman-Ford recurrence in distributed form: every
        router repeatedly sends its distance vector to its neighbours and relaxes its own labels. The method needs no
        global knowledge but converges slowly after a failure (the count-to-infinity problem), which is why RIP limits
        the path length to 15 hops and why loop-free refinements such as the diffusing update algorithm
        [@garcia1993] were developed [@bertsekas1992;@kurose2021]. *Link-state* protocols were introduced in the ARPANET
        at the end of the 1970s [@mcquillan1980] and are today represented by OSPF [@moy1998] and IS-IS [@callon1990]: every router
        floods the state of its links, all routers hold an identical copy of the topology and each one computes a
        shortest path tree rooted at itself with Dijkstra's algorithm, called SPF in this context. Networks of large
        operators contain thousands of routers per area, and the topology of the Internet at the level of autonomous
        systems exhibits heavy-tailed degree distributions [@faloutsos1999;@barabasi1999], very different from the
        near-planar structure of road networks [@newman2018;@medhi2017]."""),
        P("""The quantity that matters for a routing protocol is the *convergence time* after a topology change.
        Francois et al. showed that sub-second convergence of a link-state protocol is achievable in large networks and
        analysed its components -- failure detection, flooding, SPF computation and update of the forwarding table
        [@francois2005]. Two mechanisms depend directly on the speed of shortest path computation. First, routers avoid
        recomputing the tree from scratch: the *incremental SPF* described already for the ARPANET [@mcquillan1980]
        repairs only the part of the tree affected by the change. The theory of such dynamic algorithms was developed by
        Ramalingam and Reps [@ramalingam1996], whose algorithm runs in time bounded by a function of the size of the
        change in the output rather than of the size of the graph, by Frigioni et al. [@frigioni2000] and, specifically
        for routers, by Narváez et al. [@narvaez2000;@narvaez2001]; surveys are given in [@demetrescu2004;@ferone2017].
        Second, IP fast reroute with loop-free alternates [@atlas2008] requires, in addition to the router's own tree,
        the shortest path tree of every neighbour, which multiplies the number of SPF runs."""),
        P("""Shortest paths are also the building block of more complex routing tasks: the optimisation of OSPF weights
        for traffic engineering, which is NP-hard and is solved by local search that evaluates thousands of weight
        settings [@fortz2000]; quality-of-service routing with several additive constraints, which is NP-complete in
        general [@wang1996]; the computation of $k$ shortest paths [@yen1971] and of disjoint path pairs for protection
        [@suurballe1984]; and routing in low-earth-orbit satellite constellations, whose topology changes continuously
        [@handley2018]. In a software-defined network all these computations are concentrated in the controller
        [@kreutz2015], so that its scalability is directly bounded by the efficiency of the underlying shortest path
        routine."""),
        H2("Conclusions of the review", "sec:gap"),
        P("""The review leads to three observations that define the experimental programme of the thesis. First,
        theoretical bounds do not order the algorithms by practical speed, and the published comparisons use different
        codes, machines and inputs; a comparison inside one framework is needed to separate the effect of the algorithm
        from the effect of the implementation. Second, speed-up techniques have been engineered and evaluated almost
        exclusively on road networks, while the networks of interest in communication systems have a different
        structure. Third, the dynamic setting that is typical for routing protocols is rarely measured together with the
        static algorithms, so that the practical gain of incremental computation relative to a well-implemented
        recomputation is not obvious. Chapters 2 and 3 address these points."""),
    ]
