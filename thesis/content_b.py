"""Thesis content, part B: chapter 2 (development of the framework and methodology)."""
from content_a import ALG, AST, EQ, FIG, H1, H2, H3, OL, P, TAB, UL


def fmt(n):
    return f"{n:,}"


def chapter2(S):
    G = S["graphs"]
    graph_rows = []
    kinds = {"NY-d": "road, New York City", "BAY-d": "road, San Francisco Bay Area", "COL-d": "road, Colorado", "FLA-d": "road, Florida",
             "GRID-1000x1000": "synthetic, 1000 × 1000 grid", "GNM-1M": "synthetic, random $G(n, m)$",
             "BA-1M": "synthetic, scale-free (Barabási-Albert)", "RGG-1M": "synthetic, random geometric",
             "SKITTER": "measured, Internet routers", "CAIDA-AS": "measured, autonomous systems"}
    for name, kind in kinds.items():
        if name not in G:
            continue
        g = G[name]
        graph_rows.append([name, kind, fmt(g["n"]), fmt(g["m"]), f"{g['avgdeg']:.2f}", fmt(g["maxdeg"]), fmt(g["maxw"]), fmt(g["hops"])])
    return [
        H1("Development of the algorithms and of the experimental framework", "ch:development"),
        H2("Requirements and architecture", "sec:architecture"),
        P("""The comparison planned in Chapter 1 is meaningful only if all algorithms are implemented with the same care
        and measured under the same conditions. The framework developed in this work, called *spbench*, was therefore
        designed around four requirements: (R1) one graph representation shared by all algorithms; (R2) priority queues
        that are interchangeable behind a common interface, so that Dijkstra's algorithm is written once; (R3) operation
        counters (scanned vertices, relaxed arcs, rounds) next to wall-clock time, because counters are independent of
        the machine; (R4) built-in verification of every result. Figure {ref:fig:architecture} shows the resulting
        structure. The algorithmic core is a header-only C++17 library of about 1,300 lines (plus a driver of about 470 lines) without external
        dependencies; a command-line driver exposes the commands *test*, *info*, *sssp*, *queue*, *subtree*, *p2p*, *dyn* and *dyn2*, which print raw
        measurements as CSV records; two Python scripts run the complete experimental plan and turn the raw records into
        the tables and figures of Chapter 3."""),
        FIG("fig:architecture", "fig_architecture", "Architecture of the experimental framework", width=15.5),
        P("""The network is stored in the compressed sparse row (CSR) format: an array `first` of $n + 1$ offsets and an
        array of $m$ arc records (head vertex and 32-bit weight), so that the arcs leaving a vertex occupy a contiguous
        block of memory. The representation needs $4(n + 1) + 8m$ bytes -- 25.8 MB for the largest road network used
        here -- and is the layout used by the fastest published codes [@bast2016;@mehlhorn2008]. Distances are 64-bit
        integers. Undirected links are stored as two opposite arcs; parallel links are merged (the cheapest is kept) and
        every input is reduced to its largest connected component."""),
        H2("Single-source algorithms", "sec:impl-sssp"),
        P("""Dijkstra's algorithm is implemented once as a template over the priority queue (Algorithm {ref:alg:dijkstra}).
        The queue interface consists of `update(v, key)`, which inserts a vertex or decreases its key, and `pop()`.
        Queues without a decrease-key operation implement `update` as a plain insertion; the resulting duplicate entries
        are recognised in line 5 because their key is larger than the current label ("lazy deletion")."""),
        ALG("alg:dijkstra", "Dijkstra's algorithm, generic in the priority queue Q", [
            "for all v in V: d[v] <- INF",
            "d[s] <- 0;  Q.update(s, 0)",
            "while Q is not empty:",
            "    (key, u) <- Q.pop()",
            "    if key > d[u]: continue              // stale entry of a lazy queue",
            "    for each arc (u, v) with weight w:   // scan u",
            "        if key + w < d[v]:",
            "            d[v] <- key + w;  parent[v] <- u",
            "            Q.update(v, d[v])            // insert or decrease-key",
        ]),
        P("""Six queues were implemented (Table {ref:tab:implemented}). The *addressable d-ary heap* keeps the heap in an
        array together with the position of every vertex, which makes decrease-key possible; $d$ is a template
        parameter, and $d = 2, 4, 8$ are evaluated. A larger $d$ makes the tree shallower and places the children of a
        node in one cache line at the price of more comparisons per level. The *pairing heap* is the two-pass variant
        of [@fredman1986], stored in arrays indexed by vertex. The *lazy binary heap* is the standard library
        `priority_queue` with duplicate entries, the variant found in most textbooks. The *radix heap* is the one-level
        monotone structure of [@ahuja1990] with 65 buckets for 64-bit keys: bucket $i$ holds the keys that differ from
        the last extracted minimum first in bit $i$, so that an element moves only towards lower buckets and each
        element is moved only about $\\log C$ times. *Dial's algorithm* uses a circular array of $C + 1$ buckets."""),
        P("""Three label-correcting algorithms complete the set: Bellman-Ford with in-place updates and termination as
        soon as a round changes no label; the queue-based variant of Moore (SPFA); and SPFA with the SLF rule. They are
        included because they are the centralised counterparts of distance-vector routing and because, unlike
        Dijkstra's algorithm, they need no priority queue at all."""),
        TAB("tab:implemented", "Single-source algorithms implemented in the framework",
            ["Identifier", "Algorithm", "Queue discipline", "Worst case"],
            [["dijkstra_binary", "Dijkstra", "addressable binary heap", "$O((n + m) \\log n)$"],
             ["dijkstra_4ary, _8ary", "Dijkstra", "addressable 4-ary / 8-ary heap", "$O((n + m) \\log n)$"],
             ["dijkstra_pairing", "Dijkstra", "pairing heap", "$O((n + m) \\log n)$"],
             ["dijkstra_lazy", "Dijkstra", "binary heap, lazy deletion", "$O(m \\log n)$"],
             ["dijkstra_radix", "Dijkstra", "radix heap, lazy deletion", "$O(m \\log C)$"],
             ["dial", "Dial", "$C + 1$ circular buckets", "$O(m + D)$"],
             ["bellman_ford", "Bellman-Ford", "rounds over all arcs", "$O(nm)$"],
             ["spfa", "Bellman-Ford-Moore", "FIFO queue", "$O(nm)$"],
             ["spfa_slf", "Bellman-Ford-Moore", "deque, small label first", "$O(nm)$"]],
            widths=[3.8, 3.4, 5.2, 3.6], left=True),
        P("""In the table $D$ denotes the largest finite distance; the bound of Dial's algorithm is stated in this form
        because the implementation steps through the distance values one by one. In the lazy variants the queue may hold one
        entry per relaxed arc, which gives $O(m \\log m) = O(m \\log n)$ for the binary heap and $O(m \\log C)$ for the
        radix heap."""),
        H2("Point-to-point algorithms", "sec:impl-p2p"),
        P("""Point-to-point queries are answered by five techniques. All of them use a search workspace whose labels are
        reset by walking over the list of touched vertices, so that the cost of a query is proportional to its search
        space and not to $n$. The priority queue is the addressable 4-ary heap."""),
        P("""**Dijkstra with early termination** stops when the target is removed from the queue.
        **Bidirectional Dijkstra** runs a forward search from $s$ and a backward search from $t$, always advancing the
        search with the smaller queue minimum. Every time an arc $(u, v)$ is relaxed in one direction and $v$ already
        carries a label of the opposite direction, the candidate $\\mu = \\min(\\mu, d_f(u) + w(u, v) + d_b(v))$ is
        updated; the search stops when"""),
        EQ("\\min Q_f + \\min Q_b \\ge \\mu,", "eq:bidir"),
        P("""The criterion is safe because every vertex whose distance from $s$ is smaller than $\\min Q_f$ has already
        been scanned by the forward search, and correspondingly for the backward search: a path that has not been
        examined as a candidate must contain an arc between a vertex that is still unscanned forward and one that is
        still unscanned backward, and is therefore at least as long as the left-hand side (a full proof is given in
        [@goldberg2005]). The search also stops when one of the queues becomes empty; in that case $s$ and $t$ are
        either joined by the best candidate found or not connected at all."""),
        P("""**A""" + AST + """ and ALT.** For networks embedded in the plane whose weights are not smaller than the
        Euclidean length of the link, the Euclidean distance to the target, rounded down to an integer, is a consistent bound (the weights are the lengths rounded up); this classical
        A""" + AST + """ variant is evaluated on the geometric networks only. The ALT algorithm needs no coordinates. Let
        $L$ be a set of $k$ landmarks and let the distances $\\delta(\\ell, v)$ from every landmark to every vertex be
        precomputed by $k$ runs of Dijkstra's algorithm. In an undirected network the triangle inequality gives
        $\\delta(v, t) \\ge |\\delta(\\ell, t) - \\delta(\\ell, v)|$ for every landmark, and therefore"""),
        EQ("\\pi_t(v) = \\max_{\\ell \\in L} |\\delta(\\ell, t) - \\delta(\\ell, v)|", "eq:alt"),
        P("""is a lower bound on $\\delta(v, t)$. It is consistent: for an arc $(u, v)$ and any landmark,
        $|\\delta(\\ell, t) - \\delta(\\ell, u)| \\le |\\delta(\\ell, t) - \\delta(\\ell, v)| + w(u, v)$ since
        $|\\delta(\\ell, u) - \\delta(\\ell, v)| \\le w(u, v)$, and the maximum of consistent bounds is consistent
        [@goldberg2005]. The quality of the bound depends on the position of the landmarks; the implementation uses the
        *farthest* selection rule: the first landmark is the vertex farthest from a random vertex, and every further
        landmark is the vertex that maximises the distance to the nearest landmark chosen so far. The distances are
        stored as 32-bit integers in an $n \\times k$ array arranged by vertex, so that the evaluation of
        ({ref:eq:alt}) reads one contiguous block; the memory requirement is $4kn$ bytes."""),
        P("""**Contraction hierarchies.** The preprocessing removes ("contracts") the vertices one by one in order of
        increasing importance. When a vertex $v$ is contracted, a shortcut arc $(u, x)$ of weight
        $w(u, v) + w(v, x)$ is inserted for every pair of its remaining neighbours for which the path through $v$ may be
        the only shortest path; this is decided by a local *witness search* from $u$ that ignores $v$. The search is
        cut off after a fixed number of scanned vertices -- if no witness is found in time, the shortcut is inserted,
        which costs memory but never correctness. Following [@geisberger2008], the contraction order is determined by a
        priority that is recomputed lazily:"""),
        EQ("p(v) = 4 (s(v) - \\deg(v)) + 2 c(v) + h(v),", "eq:priority"),
        P("""where $s(v)$ is the number of shortcuts that the contraction of $v$ would create, $\\deg(v)$ its current
        degree, $c(v)$ the number of already contracted neighbours and $h(v)$ the level of $v$ in the hierarchy built so
        far. The first term keeps the graph sparse, the other two spread the contraction uniformly over the network.
        The witness search is limited to 64 scanned vertices while priorities are estimated and to 500 when a vertex is
        actually contracted. The result is the *upward graph*, which contains for every vertex only the arcs to
        neighbours contracted later. A query (Algorithm {ref:alg:chquery}) is a bidirectional Dijkstra search in which
        both directions relax only upward arcs; a shortest path between any two vertices is guaranteed to have an
        "up-down" representation in the graph with shortcuts, so the two searches meet at its highest vertex
        [@geisberger2012]. The *stall-on-demand* optimisation (line 6) does not relax the arcs of a vertex whose label
        is provably not a shortest distance because a higher neighbour offers a shorter way to it. The implementation
        handles undirected networks and returns distances; unpacking the shortcuts into the original path is not
        implemented."""),
        ALG("alg:chquery", "Distance query in a contraction hierarchy (upward graph G_up)", [
            "d_f[s] <- 0; d_b[t] <- 0; Q_f <- {s}; Q_b <- {t}; mu <- INF",
            "while Q_f or Q_b is not empty:",
            "    drop a queue whose minimum key is >= mu",
            "    X <- next non-empty direction (alternating);  Y <- the other one",
            "    (key, u) <- Q_X.pop();   mu <- min(mu, key + d_Y[u])",
            "    if some upward arc (u, x) has d_X[x] + w(u, x) < key: continue   // stall",
            "    for each upward arc (u, x) with weight w:",
            "        if key + w < d_X[x]:  d_X[x] <- key + w;  Q_X.update(x, d_X[x])",
            "return mu",
        ]),
        H2("Incremental repair of the shortest path tree", "sec:dynamic"),
        P("""A link-state router keeps the shortest path tree $T$ rooted at itself, represented by the labels $d(v)$ and
        the parent pointers. When the cost of a link changes, the tree has to be brought up to date. The algorithm
        implemented and analysed in this work is the simplest member of the family of dynamic algorithms of Ramalingam
        and Reps [@ramalingam1996] and Narváez et al. [@narvaez2000]: discard the labels of the subtree below the
        changed link, re-attach its vertices, and run Dijkstra's algorithm inside it. It treats an undirected link
        $\\{a, b\\}$ whose cost changes from $w$ to $w'$; a failure is the case $w' = \\infty$ and a recovery the case
        $w = \\infty$. Besides the labels and parent pointers that a router stores anyway, it uses only reusable work
        arrays (one mark per vertex and the priority queue). The scheme itself is known; the contribution of this work
        is a complete proof of its correctness for both directions of change, an exact characterisation of its
        expected cost (Proposition 2.3) and its measurement against recomputation. The more refined algorithms of
        [@ramalingam1996;@narvaez2000] were not implemented for comparison."""),
        P("""*Cost decrease.* If $d(a) + w' < d(b)$, the label of $b$ is lowered and $b$ is inserted into a priority
        queue (symmetrically for $a$); then the main loop of Algorithm {ref:alg:dijkstra} is run from this queue. Only
        vertices whose distance actually decreases enter the queue."""),
        P("""*Cost increase* (Algorithm {ref:alg:repair}). If the link is not an edge of $T$, nothing has to be done.
        Otherwise let $r$ be its lower endpoint. The subtree $T_r$ of $r$ is exactly the set of vertices whose stored
        shortest path uses the link. The algorithm discards the labels of this subtree, re-attaches every vertex of the
        subtree through its best neighbour outside the subtree, and finally runs Dijkstra's main loop restricted to the
        subtree."""),
        ALG("alg:repair", "Repair of the shortest path tree after the cost of tree edge (p, r) increased", [
            "A <- vertices of the subtree of r in T        // found via parent pointers",
            "for all v in A: d[v] <- INF;  parent[v] <- none",
            "for all v in A:                               // re-attach from outside A",
            "    for each arc (v, x) with x not in A and d[x] < INF:",
            "        if d[x] + w(x, v) < d[v]:  d[v] <- d[x] + w(x, v);  parent[v] <- x",
            "    if d[v] < INF: Q.update(v, d[v])",
            "while Q is not empty:                         // Dijkstra restricted to A",
            "    (key, u) <- Q.pop()",
            "    for each arc (u, v) with weight w:",
            "        if key + w < d[v]:  d[v] <- key + w;  parent[v] <- u;  Q.update(v, d[v])",
        ]),
        P("""**Theorem 2.1.** Let $d$ and $T$ be the correct distances and a shortest path tree for the weights $w$, and
        let the weight of one link increase. After Algorithm {ref:alg:repair}, $d(v) = \\delta'(s, v)$ for all
        $v \\in V$, where $\\delta'$ denotes distances under the new weights, and the parent pointers form a shortest
        path tree.""", italic=True),
        P("""*Proof.* Let $A$ be the vertex set of the subtree $T_r$. Call a label *sound* if it is $\\infty$ or the length
        of some path from $s$ under the new weights. When the main loop starts (line 7) all labels are sound: outside
        $A$ they are the lengths of tree paths that avoid the link, and inside $A$ they are $\\infty$ or of the form
        $d(x) + w'(x, v)$ with $x \\notin A$. Line 10 adds an arc weight to a sound label, so soundness is an invariant
        and $d(v) \\ge \\delta'(s, v)$ holds throughout. In particular a vertex that is unreachable under the new weights
        keeps the label $\\infty$. (i) *Outside A.* For $v \\notin A$ the tree path does not contain the link, hence
        $\\delta'(s, v) \\le d(v)$; no distance decreases when a weight increases, so $d(v) = \\delta'(s, v)$ already
        before the repair. By soundness line 10 can never lower such a label, so these vertices never enter the queue
        and the main loop is confined to $A$. (ii) *Inside A.* Since the weights are non-negative, every key inserted
        in line 10 is at least the key just removed; keys leave the queue in non-decreasing order and every vertex is
        scanned at most once, with its final label. Suppose some vertex ends with a label larger than its distance,
        let $P$ be a shortest path to it under the new weights, $y$ the first vertex of $P$ whose final label is too
        large and $x$ its predecessor, so that $d(x) = \\delta'(s, x)$ and $\\delta'(s, y) = d(x) + w'(x, y)$. If
        $x \\notin A$, lines 3-6 gave $y$ a label of at most $d(x) + w'(x, y)$. If $x \\in A$, then $x$ entered the
        queue when it received its final label and relaxed the arc $(x, y)$ when it was scanned. Both cases contradict
        the choice of $y$; hence all labels are exact. (iii) *Tree.* A parent pointer is set to the vertex whose label
        produced the final label of the child, so every pointer satisfies $d(v) = d(p) + w'(p, v)$. A parent inside
        $A$ is scanned before its child receives that label, and a parent outside $A$ belongs to the untouched part
        of $T$; the pointers therefore contain no cycle and form a shortest path tree. □"""),
        P("""**Theorem 2.2.** Let $d$ and $T$ be correct for the weights $w$, and let the weight of one link decrease (or a
        failed link recover). After the cost-decrease procedure, $d(v) = \\delta'(s, v)$ for all $v \\in V$ and the parent
        pointers form a shortest path tree.""", italic=True),
        P("""*Proof.* Every old label is the old length of a path whose new length is not larger, and every new label
        is obtained by adding an arc weight to a label, so $d(v) \\ge \\delta'(s, v)$ throughout. Suppose some vertex
        ends with a label that is too large; let $P$ be a shortest path to it under the new weights, $y$ the first
        vertex of $P$ with a wrong final label and $x$ its predecessor, which carries its exact distance. If $(x, y)$
        is the changed link, it was relaxed either by the initial test or, if the label of $x$ was lowered later, when
        $x$ was scanned. If $(x, y)$ is another arc and the label of $x$ was never lowered, the old optimality
        condition ({ref:eq:optimality}) already gave $d(y) \\le d(x) + w(x, y)$; if it was lowered, $x$ was scanned
        afterwards and relaxed $(x, y)$. In all cases the final label of $y$ is at most $\\delta'(s, y)$, a
        contradiction. The tree property follows as in Theorem 2.1. □"""),
        P("""**Proposition 2.3.** Let $T$ be a shortest path tree with root $s$, and let one of its links, chosen uniformly
        at random, fail. The expected number of vertices whose labels Algorithm {ref:alg:repair} discards equals the
        mean depth, counted in links of $T$, of the vertices other than $s$.""", italic=True),
        P("""*Proof.* The subtree below the tree link $(p, v)$ consists of exactly those vertices whose tree path contains
        that link. Summing the subtree sizes over all links of $T$ therefore counts every vertex once for each link
        of its tree path, that is, depth-many times; dividing both sums by the number of tree links gives the claim. □"""),
        P("""*Complexity.* Let $m_A$ be the number of arcs incident to $A$. Collecting the subtree and re-attaching take
        $O(m_A)$ time, and the restricted Dijkstra search takes $O((|A| + m_A) \\log |A|)$ with the heap used in the
        implementation. Because the mark array and the queue persist between updates, the running time depends on the
        size of the affected subtree only, not on $n$. By Proposition 2.3 its expectation is governed by the depth of
        the tree: shallow networks are repaired almost for free. In the worst case (failure of a link next to the
        root that carries the whole tree) $A$ is almost the whole network and the algorithm degenerates to a full
        recomputation with a constant-factor overhead. Note that $A$ is the set of discarded labels, which may be
        larger than the set of vertices whose distance actually changes: the algorithm of [@ramalingam1996] would not
        touch vertices of $T_r$ that possess an alternative shortest path of equal length, at the price of
        additional bookkeeping. Section {ref:sec:res-dynamic} measures $A$ exactly and the resulting running
        times."""),
        H2("Experimental methodology", "sec:methodology"),
        H3("Networks"),
        P("""Two groups of networks are used (Table {ref:tab:graphs}). The first group consists of four road networks of
        the 9th DIMACS Implementation Challenge [@demetrescu2009], the standard benchmark of the field, each in two
        versions: with physical distances (suffix -d) and with travel times (suffix -t) as weights. The second group
        consists of synthetic topologies with about one million vertices that span the structural range of
        communication networks: a square grid as an extreme case of a regular planar network; an Erdős-Rényi
        random graph $G(n, m)$ [@erdos1959] as a structure-free network of small diameter (called "small-world" below
        in this loose sense: every vertex is a few hops from every other); a Barabási-Albert
        preferential-attachment graph [@barabasi1999], whose power-law degree distribution resembles that of the
        Internet at the level of autonomous systems [@faloutsos1999]; and a random geometric graph [@penrose2003] in
        which two nodes are linked when they are closer than a fixed radius and the cost of a link equals its length --
        the usual model of wireless ad hoc and sensor networks and, like the Waxman model [@waxman1988], an example of
        a geographically embedded topology. Weights of the first three synthetic families are uniform random integers
        from $[1, 1000]$ unless stated otherwise. All generators are seeded and deterministic. Smaller instances of
        the same families are used where preprocessing would otherwise be infeasible. A third group consists of two
        measured Internet topologies from the Stanford Large Network Dataset Collection: SKITTER, a router-level map
        of the Internet obtained from traceroutes, and CAIDA-AS, the graph of relationships between autonomous systems
        of November 2007. Both are unweighted; like the synthetic networks they are given uniform random integer
        weights from $[1, 1000]$, so their topology is real while their link costs are not."""),
        TAB("tab:graphs", "Networks used in the experiments (largest connected component; arcs = directed arcs)",
            ["Name", "Type", "Vertices", "Arcs", "Avg. degree", "Max. degree", "Max. weight", "Hop eccentricity"],
            graph_rows, size=9, widths=[2.6, 4.6, 1.8, 1.8, 1.4, 1.4, 1.5, 1.4]),
        P("""The last column of the table is the eccentricity, in hops, of a peripheral vertex found by repeated
        farthest-vertex sweeps; it illustrates the difference between the "deep" road, grid and geometric networks
        (hundreds to thousands of hops) and the networks of small diameter (ten to thirty hops)."""),
        H3("Environment, measurements and verification"),
        P("""All experiments were run on one machine: Intel Core i5-12500H processor, 16 GB of memory, Windows 11; the
        code was compiled with GCC 16.2 (MinGW-w64) with the options `-O3 -march=native`. All algorithms are sequential
        and the experiments were executed one after another. Because the processor combines performance and
        efficiency cores, between which the operating system may move a process at any time, every run was pinned to
        one performance core and started with high priority; without this precaution the timings varied by up to a
        factor of two. Time is measured with the
        monotonic clock of the C++ standard library, whose resolution on this system is 0.1 microseconds, and includes
        the initialisation of labels and queues (which differs between structures: an addressable heap initialises
        an array of $n$ positions, Dial's algorithm $C + 1$ buckets); reading or generating the graph is excluded. The following protocol is applied:"""),
        UL("*single-source experiments*: 10 random sources per network, the same sources for all algorithms; the median time is reported, and the minimum and maximum are listed in Appendix B. To assess the variation between instances, the synthetic networks were also generated with two further seeds;",
           "*point-to-point experiments*: 1,000 source-target pairs chosen uniformly at random, identical for all techniques; every query is executed three times and the smallest time is taken; the mean over the pairs of this time and of the number of scanned vertices is reported. For the networks on which all techniques can be preprocessed the whole query experiment was carried out twice, and for every query and technique the smaller of the two times is used, so that disturbances by other activity on the machine are suppressed in the same way for all techniques. Speed-ups are ratios of mean times, with 95 per cent bootstrap confidence intervals in Appendix B. In addition, the Dijkstra-rank methodology of [@sanders2005] is used: for a random source, the targets are the vertices scanned as the $2^6$-th, $2^7$-th, ... by Dijkstra's algorithm, which shows the dependence of the query time on the locality of the query;",
           "*dynamic experiments*: (a) for 3 random roots, 1,000 rounds in which a uniformly random link of the current tree is closed, the tree is repaired, the link is reopened and the tree is repaired again; the time of every repair and the number of discarded labels are recorded, and after every 25th closure and reopening the result is compared with a recomputation. The time of a full recomputation with the same heap is measured five times per root. The whole experiment was carried out twice with the same random seeds, so that both runs contain the same events, and every time is the smaller of the two measurements. (b) For 10 roots the size of the subtree below every tree link is computed exactly, which gives the complete distribution of the affected region without sampling. (c) A smaller experiment with three event types (failure of a random link, failure of a tree link, doubling of the cost of a tree link; 150 events each, every one verified against recomputation) is reported in Appendix B."),
        P("""Correctness is verified at two levels. The command *test* cross-checks all algorithms on twelve random networks
        of different families, two of them with zero-weight links: every single-source algorithm against Bellman-Ford, every point-to-point technique
        against Dijkstra's algorithm on 300 random pairs per network, and the dynamic tree against recomputation after
        each of 400 random updates, including the validity of the parent pointers -- 24,960 comparisons in total, all of
        which pass. In addition, every record of the experiments carries a flag that states whether the result agrees
        with the reference algorithm (a checksum of the distance array for single-source runs, the distance for
        queries, the complete distance array for updates), and the analysis script reports the number of disagreements.
        This number is zero in all experiments reported below."""),
    ]
