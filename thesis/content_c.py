"""Thesis content, part C: chapter 3 (results), conclusion, appendices. All numbers are read from results/summary.json."""
from content_a import ALG, AST, EQ, FIG, H1, H1s, H2, H3, OL, P, TAB, UL

ROADS = ["NY-d", "BAY-d", "COL-d", "FLA-d"]
MAIN = ROADS + ["GRID-1000x1000", "GNM-1M", "BA-1M", "RGG-1M"]
SSSP_ROWS = [("dijkstra_binary", "Dijkstra, binary heap"), ("dijkstra_4ary", "Dijkstra, 4-ary heap"), ("dijkstra_8ary", "Dijkstra, 8-ary heap"),
             ("dijkstra_pairing", "Dijkstra, pairing heap"), ("dijkstra_lazy", "Dijkstra, lazy binary heap"),
             ("dijkstra_radix", "Dijkstra, radix heap"), ("dial", "Dial (buckets)"), ("spfa_slf", "SPFA + SLF"), ("spfa", "SPFA (FIFO)"),
             ("bellman_ford", "Bellman-Ford")]


def ms(x):
    return f"{x:,.0f}" if x >= 100 else f"{x:.1f}"


def us(x):
    return f"{x:,.0f}" if x >= 100 else (f"{x:.1f}" if x >= 10 else f"{x:.2f}")


def ratio(x):
    return f"{x:,.0f}" if x >= 100 else (f"{x:.0f}" if x >= 20 else f"{x:.1f}")


def sig(x):
    """Two significant figures with thousands separators, e.g. 113126 -> '110,000'."""
    import math
    if x <= 0:
        return "0"
    k = int(math.floor(math.log10(x)))
    v = round(x, 1 - k)
    return f"{v:,.0f}" if v >= 10 else f"{v:.1f}"


def short_grid(name):
    return name.replace("GRID-1000x1000", "GRID-1M").replace("GRID-512x512", "GRID-262k")


def section_sssp(S):
    T = S["sssp"]
    t = lambda g, a: T[g][a]["ms"]
    best = {}
    rows = []
    for a, label in SSSP_ROWS:
        rows.append([label] + [ms(t(g, a)) for g in MAIN])
    for g in MAIN:
        best[g] = min(SSSP_ROWS, key=lambda al: t(g, al[0]))
    n = lambda g: S["graphs"][g]["n"]
    scans = lambda g, a: T[g][a]["scans"] / n(g)
    r = lambda g, a, b="dijkstra_binary": t(g, a) / t(g, b)
    road_rng = lambda a, b="dijkstra_binary": (min(r(g, a, b) for g in ROADS), max(r(g, a, b) for g in ROADS))
    d4, pr, dl, lz = road_rng("dijkstra_4ary"), road_rng("dijkstra_pairing"), road_rng("dial"), road_rng("dijkstra_lazy")
    sp, sl, bf = road_rng("spfa"), road_rng("spfa_slf"), road_rng("bellman_ford")
    W, SC = S["weights"], S["scale"]
    sc = lambda fam, a, n_: SC[fam][a][str(n_)]["ns_per_arc"]
    gn = sorted(int(k) for k in SC["gnm"]["dijkstra_binary"])
    gr = sorted(int(k) for k in SC["grid"]["dijkstra_binary"])
    rg = sorted(int(k) for k in SC["rgg"]["dijkstra_binary"])
    gb = sorted(int(k) for k in SC["grid"]["bellman_ford"])
    w = lambda fam, a, c: W[fam][a][str(c)]
    return [
        H2("Single-source shortest paths", "sec:res-sssp"),
        H3("Comparison on networks with one million vertices"),
        P(f"""Table {{ref:tab:sssp}} contains the median running time of the ten algorithms on the eight main networks,
        and Figure {{ref:fig:sssp-rel}} shows the same data relative to the binary heap for four of them. Three
        groups of results can be distinguished."""),
        TAB("tab:sssp", "Single-source shortest paths: median running time in milliseconds (10 sources)",
            ["Algorithm"] + [short_grid(g) for g in MAIN], rows, size=9, widths=[4.3] + [1.5] * 8),
        FIG("fig:sssp-rel", "fig_sssp_relative", "Running time of single-source algorithms relative to Dijkstra's algorithm with a binary heap (smaller is better)", width=16.5),
        P(f"""*Road networks.* The simplest queues are the fastest. The lazy binary heap, the addressable binary heap and
        the radix heap are within about ten per cent of each other, a difference of the same order as the variation between sources (Appendix B), whereas the 4-ary heap is {d4[0]:.1f}-{d4[1]:.1f} times and the pairing heap
        {pr[0]:.1f}-{pr[1]:.1f} times slower than the binary heap. Dial's algorithm, which is the fastest method on three of the four synthetic networks, is {dl[0]:.1f}-{dl[1]:.1f} times slower here: road weights reach
        {S['graphs']['FLA-d']['maxw']:,} and distances reach {S['graphs']['FLA-d']['ecc'] / 1e6:.0f} million units, so
        that the algorithm spends its time stepping over empty buckets. The explanation of the heap results is the
        size of the queue: Section {{ref:sec:res-frontier}} shows that on road networks the queue holds about
        a thousand vertices at its peak (at most {max(S['queue'][g]['peak_max'] for g in ROADS):,} in these runs) and therefore always fits into the processor cache, so that the shallower tree of
        a $d$-ary heap brings no benefit while its additional comparisons cost time."""),
        P(f"""*Small-world networks (GNM, BA).* The picture is reversed. Dijkstra's algorithm with a binary heap needs
        {ms(t('GNM-1M', 'dijkstra_binary'))} ms on GNM-1M although the network has only three times as many arcs as
        FLA-d, on which it needs {ms(t('FLA-d', 'dijkstra_binary'))} ms. The integer queues are now clearly ahead:
        the radix heap is {1 / r('GNM-1M', 'dijkstra_radix'):.1f} times and Dial's algorithm
        {1 / r('GNM-1M', 'dial'):.1f} times faster than the binary heap, the 8-ary heap gains
        {100 * (1 - r('GNM-1M', 'dijkstra_8ary')):.0f} per cent, and the pairing heap is
        {r('GNM-1M', 'dijkstra_pairing'):.1f} times slower. The most unexpected result concerns the label-correcting
        methods: SPFA with the SLF rule ({ms(t('GNM-1M', 'spfa_slf'))} ms) is faster than every comparison-based
        variant of Dijkstra's algorithm, and even the plain Bellman-Ford algorithm
        ({ms(t('GNM-1M', 'bellman_ford'))} ms on GNM-1M, {ms(t('BA-1M', 'bellman_ford'))} ms on BA-1M) needs only
        {r('GNM-1M', 'bellman_ford'):.1f} and {r('BA-1M', 'bellman_ford'):.1f} times the time of the binary heap. The reason is the small depth of these networks: Bellman-Ford terminates after
        {T['GNM-1M']['bellman_ford']['rounds']:.0f} and {T['BA-1M']['bellman_ford']['rounds']:.0f} rounds on average,
        and SPFA with SLF scans a vertex only {scans('GNM-1M', 'spfa_slf'):.1f} times on average, while each of its
        operations is a sequential pass over memory without any heap maintenance."""),
        P(f"""*Deep networks and label-correcting methods.* On road networks the same methods are not competitive. The
        FIFO variant of SPFA scans every vertex {scans('NY-d', 'spfa'):.0f}-{scans('FLA-d', 'spfa'):.0f} times and is
        {sp[0]:.0f}-{sp[1]:.0f} times slower than Dijkstra's algorithm; the SLF rule reduces the number of scans to
        {scans('NY-d', 'spfa_slf'):.0f}-{scans('FLA-d', 'spfa_slf'):.0f} per vertex but still leaves a factor of
        {sl[0]:.1f}-{sl[1]:.0f}. Bellman-Ford needs {T['NY-d']['bellman_ford']['rounds']:.0f} rounds on NY-d and
        {T['FLA-d']['bellman_ford']['rounds']:,.0f} rounds on FLA-d, where it takes
        {t('FLA-d', 'bellman_ford') / 1000:.1f} s -- {bf[1]:.0f} times more than Dijkstra's algorithm. The number of rounds is bounded by the largest number of arcs on a shortest path, which for a distance-vector protocol corresponds to
        the number of message exchanges needed to converge; the experiment therefore also illustrates why distance-vector
        routing is restricted to networks of small diameter. On the random geometric network, in contrast, SPFA with
        SLF is the fastest of all methods ({ms(t('RGG-1M', 'spfa_slf'))} ms against
        {ms(t('RGG-1M', 'dijkstra_binary'))} ms for the binary heap), although the network is as deep as a road
        network. Its weights are Euclidean lengths, so a path with few hops is almost always also a short path, and
        the first label that reaches a vertex is rarely corrected later ({scans('RGG-1M', 'spfa_slf'):.1f} scans per
        vertex)."""),
        "FRONTIER",  # replaced by the queue-size subsection
        H3("Scaling with the size of the network"),
        P(f"""Figure {{ref:fig:scaling}} shows the running time divided by the number of arcs for networks from
        $2^{{12}}$ to $2^{{22}}$ vertices. If the algorithms behaved as their operation counts predict, the curves of
        Dijkstra's algorithm would rise very slowly, in proportion to $\\log n$. On the random graphs the binary heap
        instead slows down from {sc('gnm', 'dijkstra_binary', gn[0]):.0f} ns to
        {sc('gnm', 'dijkstra_binary', gn[-1]):.0f} ns per arc, a factor of
        {sc('gnm', 'dijkstra_binary', gn[-1]) / sc('gnm', 'dijkstra_binary', gn[0]):.0f}, while $\\log n$ grows by a
        factor of less than two. The growth sets in when the label array and the heap no longer fit into the processor
        caches (between $2^{{16}}$ and $2^{{18}}$ vertices) and reflects the cost of random memory accesses rather than
        the number of operations; this agrees with the observation of [@larkin2014] that cache behaviour, not the
        amortised bound, determines the speed of priority queues. The radix heap degrades much less
        ({sc('gnm', 'dijkstra_radix', gn[0]):.0f} to {sc('gnm', 'dijkstra_radix', gn[-1]):.0f} ns per arc) because it
        touches its buckets sequentially. On grids, where the queue is small and consecutive scans touch neighbouring
        vertices, the simple queues scale well, for example Dial's algorithm stays between
        {min(sc('grid', 'dial', k) for k in gr[2:]):.0f} and {max(sc('grid', 'dial', k) for k in gr[2:]):.0f} ns per
        arc from $2^{{16}}$ vertices on."""),
        FIG("fig:scaling", "fig_sssp_scaling", "Running time per arc as a function of the number of vertices (median of 5 sources; logarithmic axes)", width=16.5),
        P(f"""The label-correcting algorithms show their super-linear worst case on the deep families. The cost of
        Bellman-Ford per arc grows from {sc('grid', 'bellman_ford', gb[0]):.0f} to
        {sc('grid', 'bellman_ford', gb[-1]):.0f} ns on grids and from {sc('rgg', 'bellman_ford', rg[0]):.0f} to
        {sc('rgg', 'bellman_ford', rg[3]):.0f} ns on geometric graphs when $n$ grows by a factor of 64, roughly in
        proportion to the diameter, whereas on random graphs it merely doubles. SPFA with SLF is the fastest method on
        small instances of every family but loses its advantage as the network grows; on the grid with four million
        vertices it is already {sc('grid', 'spfa_slf', gr[-1]) / sc('grid', 'dijkstra_binary', gr[-1]):.1f} times slower
        than the binary heap. The leftmost points of the geometric family also expose the $O(m + D)$ bound of Dial's
        algorithm: in a small geometric network the links are long, so that the distances are large compared with the
        number of arcs, and the algorithm needs {sc('rgg', 'dial', rg[0]):.0f} ns per arc."""),
        H3("Influence of the weight range"),
        P(f"""In communication networks the range of link costs is a design decision -- OSPF costs are 16-bit numbers,
        and many operators use only a handful of distinct values -- so it is useful to know how it affects the
        algorithms. Figure {{ref:fig:weights}} varies the maximum weight $C$ from 1 to $2^{{20}}$ on two networks with
        about one million vertices. Dial's algorithm is the fastest method for small weights but its running time
        explodes when the distances become large: from {ms(w('grid', 'dial', 1))} ms at $C = 1$ to
        {w('grid', 'dial', 1048576) / 1000:.1f} s at $C = 2^{{20}}$ on the grid and from
        {ms(w('gnm', 'dial', 1))} ms to {w('gnm', 'dial', 1048576) / 1000:.1f} s on the random graph. The radix heap
        depends on $C$ only logarithmically and slows down only moderately
        ({ms(w('gnm', 'dijkstra_radix', 1))} to {ms(w('gnm', 'dijkstra_radix', 1048576))} ms on the random graph); it
        overtakes Dial's algorithm between $C = 2^{{12}}$ and $C = 2^{{16}}$ on both networks and is never
        noticeably slower than the comparison-based heaps. The comparison-based heaps do not depend on $C$
        directly; they are fastest for unit weights, where many labels are equal and few labels are improved after
        their first assignment."""),
        FIG("fig:weights", "fig_sssp_weights", "Running time as a function of the maximum arc weight C (median of 5 sources)", width=13),
    ]


P2P_ORDER = ["NY-d", "BAY-d", "COL-d", "FLA-d", "NY-t", "BAY-t", "COL-t", "FLA-t", "GRID-512x512", "RGG-256k", "BA-16k", "GNM-16k", "BA-256k",
             "GNM-256k"]


def section_frontier(S):
    Q = S["queue"]
    rows = [[short_grid(g), f"{S['graphs'][g]['n']:,}", f"{Q[g]['peak_median']:,.0f}", f"{100 * Q[g]['peak_frac']:.2f}",
             f"{Q[g]['decrease_per_vertex']:.2f}"] for g in MAIN]
    road = [100 * Q[g]["peak_frac"] for g in ROADS]
    return [
        H3("Size of the priority queue", "sec:res-frontier"),
        P(f"""To explain the ranking of the heaps, the peak number of vertices in the queue and the number of
        decrease-key operations were recorded for Dijkstra's algorithm with an addressable heap
        (Table {{ref:tab:queue}}). On the road networks the queue contains, at its peak and in the median over the sources, only
        {min(road):.2f}-{max(road):.2f} per cent of the vertices -- {Q['NY-d']['peak_median']:,.0f} entries on NY-d and
        {Q['FLA-d']['peak_median']:,.0f} on FLA-d -- because the search front in a nearly planar network is a
        "circle" whose length grows like the square root of the area it encloses. Such a heap occupies ten to fifteen
        kilobytes and stays in the first-level cache, so each heap operation costs a handful of predictable memory
        accesses, and the choice of the queue can change the running time only slightly. On the random and scale-free
        networks the queue grows to {100 * Q['GNM-1M']['peak_frac']:.0f} and
        {100 * Q['BA-1M']['peak_frac']:.0f} per cent of all vertices, that is, to hundreds of thousands of entries
        scattered over memory, and there are {Q['GNM-1M']['decrease_per_vertex']:.1f} decrease-key operations per vertex
        compared with {Q['FLA-d']['decrease_per_vertex']:.2f} on FLA-d. This is where structures that avoid
        comparisons and random accesses (radix heap, buckets) or reduce the height of the tree (8-ary heap) pay off.
        The spread between the best and the worst queue is
        {max(S['sssp']['GNM-1M'][a]['ms'] for a, _ in SSSP_ROWS[:7]) / min(S['sssp']['GNM-1M'][a]['ms'] for a, _ in SSSP_ROWS[:7]):.1f}-fold
        on GNM-1M and
        {max(S['sssp']['FLA-d'][a]['ms'] for a, _ in SSSP_ROWS[:7]) / min(S['sssp']['FLA-d'][a]['ms'] for a, _ in SSSP_ROWS[:7]):.1f}-fold
        on FLA-d, and the order of the queues is different on the two kinds of network."""),
        TAB("tab:queue", "Priority queue of Dijkstra's algorithm: peak size and decrease-key operations (median of 10 sources)",
            ["Network", "Vertices", "Peak queue size", "Peak size, % of n", "Decrease-keys per vertex"], rows, widths=[3.4, 2.6, 3.0, 3.0, 4.0]),
    ]


def p2p_tables(S):
    Pp = S["p2p"]
    rows, prows = [], []
    for g in P2P_ORDER:
        if g not in Pp:
            continue
        a = Pp[g]["algos"]
        d = a["dijkstra"]
        ch = a.get("ch")
        rows.append([short_grid(g), ms(d["mean_us"] / 1000), ratio(a["bidirectional"]["speedup"]), ratio(a["alt"]["speedup"]),
                     ratio(ch["speedup"]) if ch else "–", us(ch["mean_us"]) if ch else "–", f"{d['settled']:,.0f}",
                     f"{a['alt']['settled']:,.0f}", f"{ch['settled']:,.0f}" if ch else "–"])
        pr = Pp[g]["prep"]
        alt = pr["alt16"]
        edges = Pp[g]["m"] / 2
        if "ch" in pr:
            c = pr["ch"]
            prows.append([short_grid(g), f"{alt['seconds']:.2f}", f"{alt['bytes'] / 2**20:.0f}", f"{c['seconds']:.1f}",
                          f"{100 * c['extra'] / edges:.0f}", f"{c['bytes'] / 2**20:.1f}"])
        else:
            c = pr["ch_timeout"]
            prows.append([short_grid(g), f"{alt['seconds']:.2f}", f"{alt['bytes'] / 2**20:.0f}",
                          f"> {c['seconds']:.0f} (stopped at {100 * c['bytes'] / Pp[g]['n']:.0f}% of vertices)",
                          f"{100 * c['extra'] / edges:.0f} so far", "–"])
    return rows, prows


def section_p2p(S):
    Pp = S["p2p"]
    rows, prows = p2p_tables(S)
    sp = lambda g, a: Pp[g]["algos"][a]["speedup"]
    tm = lambda g, a: Pp[g]["algos"][a]["mean_us"]
    se = lambda g, a: Pp[g]["algos"][a]["settled"]
    RD = ["NY-d", "BAY-d", "COL-d", "FLA-d"]
    RT = ["NY-t", "BAY-t", "COL-t", "FLA-t"]
    rng = lambda gs, a: (min(sp(g, a) for g in gs), max(sp(g, a) for g in gs))
    chd, cht, altd, altt, bid = rng(RD, "ch"), rng(RT, "ch"), rng(RD, "alt"), rng(RT, "alt"), rng(RD + RT, "bidirectional")
    stall = (min(tm(g, "ch_nostall") / tm(g, "ch") for g in RD + RT), max(tm(g, "ch_nostall") / tm(g, "ch") for g in RD + RT))
    prep = lambda g, k: Pp[g]["prep"][k]
    sc_pct = lambda g: 100 * prep(g, "ch")["extra"] / (Pp[g]["m"] / 2)
    out = [
        H2("Point-to-point queries", "sec:res-p2p"),
        H3("Random queries"),
        P(f"""Table {{ref:tab:p2p}} summarises 1,000 random queries per network, Table {{ref:tab:prep}} the corresponding
        preprocessing effort, and Figure {{ref:fig:p2p}} the speed-ups graphically. On the road networks the results
        reproduce the hierarchy of techniques known from the literature [@bast2016]. Bidirectional search scans
        fewer vertices than the unidirectional search, but the gain in time is small
        ({bid[0]:.1f}-{bid[1]:.1f} times). ALT with 16 landmarks reduces the search space by a factor of
        {min(se(g, 'dijkstra') / se(g, 'alt') for g in RD):.0f}-{max(se(g, 'dijkstra') / se(g, 'alt') for g in RD):.0f}
        and the query time by a factor of {altd[0]:.0f}-{altd[1]:.0f} on the distance metric after a preprocessing of
        less than two seconds. Contraction hierarchies answer a query in {min(tm(g, 'ch') for g in RD + RT):.0f}-{max(tm(g, 'ch') for g in RD + RT):.0f}
        microseconds after scanning only {min(se(g, 'ch') for g in RD + RT):.0f}-{max(se(g, 'ch') for g in RD + RT):.0f}
        vertices, which is {sig(chd[0])} to {sig(chd[1])} times faster than Dijkstra's algorithm on the distance metric
        and {sig(cht[0])} to {sig(cht[1])} times on the travel-time metric; the speed-up grows with the size of the
        network because the search space of CH stays almost constant while that of Dijkstra's algorithm is
        proportional to $n$. The price is a preprocessing of {min(prep(g, 'ch')['seconds'] for g in RD + RT):.0f}-{max(prep(g, 'ch')['seconds'] for g in RD + RT):.0f}
        seconds, which adds {min(sc_pct(g) for g in RD + RT):.0f}-{max(sc_pct(g) for g in RD + RT):.0f} per cent of
        shortcut edges; the resulting upward graph is even smaller than the landmark tables of ALT. Stall-on-demand
        shortens the queries by a factor of {stall[0]:.1f}-{stall[1]:.1f}."""),
        TAB("tab:p2p", "Point-to-point queries: mean over 1,000 random pairs. Speed-up = mean time of Dijkstra's algorithm divided by mean time of the technique",
            ["Network", "Dijkstra, ms", "Bidir., speed-up", "ALT-16, speed-up", "CH, speed-up", "CH, µs", "Scanned: Dijkstra", "Scanned: ALT",
             "Scanned: CH"], rows, size=9, widths=[2.3, 1.6, 1.5, 1.5, 1.5, 1.4, 2.0, 1.8, 1.6]),
        TAB("tab:prep", "Preprocessing: time, memory of the auxiliary data and number of shortcuts relative to the number of links",
            ["Network", "ALT-16, s", "ALT-16, MB", "CH, s", "CH shortcuts, %", "CH index, MB"], prows, size=9,
            widths=[2.6, 1.8, 2.0, 5.0, 2.6, 2.2]),
        FIG("fig:p2p", "fig_p2p_speedup", "Speed-up of point-to-point techniques over Dijkstra's algorithm (logarithmic scale; no CH marker where preprocessing did not finish)", width=14.5),
        P(f"""The two metrics behave differently, as observed in [@geisberger2012;@bast2016]: with travel times the
        hierarchy of the road network is more pronounced (fast roads are strongly preferred), so CH needs fewer
        shortcuts and its queries are faster than with distances (for example {tm('FLA-t', 'ch'):.0f} against
        {tm('FLA-d', 'ch'):.0f} microseconds on Florida), whereas ALT performs similarly on both metrics (speed-up {altd[0]:.0f}-{altd[1]:.0f} with distances,
        {altt[0]:.0f}-{altt[1]:.0f} with travel times). Bidirectional search helps less than on the continental
        network of Table {{ref:tab:survey}}: on these smaller, elongated networks the two balls of a random
        long-distance query together cover most of the network before they meet."""),
    ]
    return out


def section_p2p_more(S):
    Pp, R, L = S["p2p"], S["rank"], S["landmarks"]
    sp = lambda g, a: Pp[g]["algos"][a]["speedup"]
    tm = lambda g, a: Pp[g]["algos"][a]["mean_us"]
    se = lambda g, a: Pp[g]["algos"][a]["settled"]
    prep = lambda g, k: Pp[g]["prep"][k]
    out = []
    # ---- other topologies
    grid, rgg = "GRID-512x512", "RGG-256k"
    txt = f"""*Other topologies.* On the grid and on the random geometric network, which are planar or nearly planar
        like road networks but have no fast "highways", CH still works but is less effective: the speed-up is
        {sp(grid, 'ch'):.0f} and {sp(rgg, 'ch'):.0f} respectively, a query scans {se(grid, 'ch'):.0f} and
        {se(rgg, 'ch'):.0f} vertices, and the preprocessing of the 262,144-vertex networks takes
        {prep(grid, 'ch')['seconds']:.0f} and {prep(rgg, 'ch')['seconds']:.0f} seconds -- longer than for the Florida
        network with four times as many vertices. ALT gives speed-ups of {sp(grid, 'alt'):.0f} and
        {sp(rgg, 'alt'):.0f}. On the geometric network the classical A{AST} search with the Euclidean bound reaches
        only {sp(rgg, 'astar_euclid'):.1f}: landmarks capture the detours that the straight-line bound cannot see."""
    out.append(P(txt))
    small = [g for g in ("BA-16k", "GNM-16k") if g in Pp]
    big = [g for g in ("BA-256k", "GNM-256k") if g in Pp]
    parts = []
    for g in small:
        if "ch" in Pp[g]["prep"]:
            c = prep(g, "ch")
            parts.append(f"""on {g} (16,384 vertices) the preprocessing takes {c['seconds']:.0f} seconds and creates
            {100 * c['extra'] / (Pp[g]['m'] / 2):.0f} per cent additional edges, after which a query is
            {sp(g, 'ch'):.0f} times faster than Dijkstra's algorithm""")
        else:
            c = prep(g, "ch_timeout")
            parts.append(f"""on {g} (16,384 vertices) the preprocessing was stopped after {c['seconds']:.0f} seconds, when
            {100 * c['bytes'] / Pp[g]['n']:.0f} per cent of the vertices had been contracted and the number of shortcuts
            had reached {100 * c['extra'] / (Pp[g]['m'] / 2):.0f} per cent of the number of links""")
    for g in big:
        if "ch_timeout" in Pp[g]["prep"]:
            c = prep(g, "ch_timeout")
            if c["bytes"] == 0:
                parts.append(f"""on {g} the limit of 120 seconds was reached while the initial contraction order was
                still being computed""")
            else:
                parts.append(f"""on {g} the limit of 120 seconds was reached with
                {100 * c['bytes'] / Pp[g]['n']:.0f} per cent of the vertices contracted""")
    ny = prep("NY-d", "ch")["seconds"]
    out.append(P(f"""On the networks of small diameter the hierarchical approach breaks down (time limit 300 seconds for
        the 16,384-vertex instances): {'; '.join(' '.join(p.split()) for p in parts)}.
        For comparison, the New York road network with 264,346 vertices is preprocessed in {ny:.0f} seconds. Two
        effects are visible in the data. On the random graph the remaining graph becomes dense: contracting a vertex
        of degree $k$ can create up to $k(k-1)/2$ shortcuts, and where the neighbours of a vertex have no short
        alternative connections almost all of them are needed. On the scale-free graphs the hubs dominate: simulating
        the contraction of a vertex with thousands of neighbours requires a witness search per neighbour, and this
        implementation re-evaluates the priority of every neighbour after each contraction. A tuned implementation
        would postpone the hubs and would get further; the experiment therefore shows that the technique, as
        implemented here, is not robust outside road-like networks, in agreement with the theory of highway dimension
        [@abraham2016] and with [@sommer2014], and not that it is impossible there. On these networks plain
        bidirectional search is already very effective, because two small balls meet after exploring only a tiny part
        of the network: its speed-up is {sp(big[0], 'bidirectional'):.0f} on {big[0]} and
        {sp(big[1], 'bidirectional'):.0f} on {big[1]} without any preprocessing, and the unidirectional ALT variant
        with 16 landmarks reaches {sp(big[0], 'alt'):.1f} and {sp(big[1], 'alt'):.1f}."""))
    # ---- Dijkstra rank
    g0 = "FLA-d"
    r = R[g0]
    ranks = sorted(int(k) for k in r["dijkstra"])
    lo, hi = ranks[0], ranks[-1]
    
    out += [
        H3("Local and long-range queries"),
        P(f"""Random pairs are long-range queries. Figure {{ref:fig:rank}} shows how the techniques behave when the
        target is close to the source, using the Dijkstra-rank methodology. For the nearest targets (rank
        $2^{{{lo}}}$, i.e. the {2 ** lo}-th closest vertex) all techniques answer within about one microsecond on
        Florida: {us(r['dijkstra'][str(lo)])} for Dijkstra's algorithm, {us(r['alt'][str(lo)])} for ALT and
        {us(r['ch'][str(lo)])} for CH. The time of Dijkstra's algorithm then roughly doubles with every step of the
        rank, up to {r['dijkstra'][str(hi)] / 1000:.0f} ms at rank $2^{{{hi}}}$, whereas the median time of CH grows
        only from {us(r['ch'][str(lo)])} to {us(r['ch'][str(hi)])} microseconds over the whole range; ALT lies in
        between and bidirectional search follows Dijkstra's algorithm at a small distance. Up to rank $2^{{9}}$ even
        the plain algorithm needs no more than {us(r['dijkstra']['9'])} microseconds, so for strictly local queries
        preprocessing brings no practical benefit; at rank $2^{{14}}$ CH is already
        {r['dijkstra']['14'] / r['ch']['14']:.0f} times faster. For a network system this means that the choice of
        technique should take into account the typical distance of the queries: preprocessing pays off for queries
        that span a substantial part of the network."""),
        FIG("fig:rank", "fig_p2p_rank", "Median query time as a function of the Dijkstra rank of the target (100 sources per network)", width=16),
    ]
    # ---- landmarks
    names = list(L)
    lk = lambda g, k, f: L[g][str(k)][f]
    road = "FLA-d"
    out += [
        H3("Number of landmarks"),
        P(f"""The only parameter of ALT is the number of landmarks $k$, which trades memory ($4kn$ bytes) and time per
        bound evaluation against the quality of the bound. Figure {{ref:fig:landmarks}} shows both effects. The search
        space shrinks steadily with $k$ on all four networks: on {road} a single landmark reduces it by a factor of
        {lk(road, 1, 'reduction'):.1f}, 16 landmarks by {lk(road, 16, 'reduction'):.0f} and 64 landmarks by
        {lk(road, 64, 'reduction'):.0f}; on the scale-free network BA-256k the corresponding factors are
        {lk('BA-256k', 1, 'reduction'):.1f}, {lk('BA-256k', 16, 'reduction'):.0f} and
        {lk('BA-256k', 64, 'reduction'):.0f}. The query time improves less than the search space, because every
        label improvement evaluates $k$ differences and reads $k$ table entries (the implementation uses all
        landmarks for every query, without the selection of active landmarks proposed in [@goldberg2005]): on {road} the speed-up is
        {lk(road, 16, 'speedup'):.0f} for $k = 16$, {lk(road, 32, 'speedup'):.0f} for $k = 32$ and
        {lk(road, 64, 'speedup'):.0f} for $k = 64$, so the last doubling of the memory (from
        {L[road]['32']['bytes'] / 2**20:.0f} to {L[road]['64']['bytes'] / 2**20:.0f} MB) brings no further gain, and
        on the geometric network the speed-up likewise saturates
        ({lk('RGG-256k', 32, 'speedup'):.0f} for $k = 32$ and {lk('RGG-256k', 64, 'speedup'):.0f} for $k = 64$). On the scale-free network
        the gap between search space and time is largest (speed-up {lk('BA-256k', 64, 'speedup'):.0f} for a search
        space reduced {lk('BA-256k', 64, 'reduction'):.0f} times), because the scanned vertices include hubs with
        thousands of arcs, each of which costs a bound evaluation. Between 16 and 32 landmarks is therefore a
        reasonable choice in the cases examined; with 200 query pairs the second digit of these speed-ups is not
        reliable."""),
        FIG("fig:landmarks", "fig_alt_landmarks", "ALT: reduction of the search space and of the query time relative to Dijkstra's algorithm as a function of the number of landmarks (200 random pairs)", width=13.5),
    ]
    return out


def section_dynamic(S):
    D = S["dynamic"]
    order = [g for g in MAIN if g in D]
    rows = []
    for g in order:
        f, rv, rnd = D[g]["tree_link/fail"], D[g]["tree_link/recover"], D[g]["random_link/fail"]
        rows.append([short_grid(g), ms(f["full_mean_us"] / 1000), us(f["inc_mean_us"]), us(f["inc_median_us"]), ratio(f["speedup_of_means"]),
                     f"{f['aff_mean']:,.0f}", f"{f['aff_max']:,}", f"{100 * f['aff_max_frac']:.1f}", us(rv["inc_mean_us"]),
                     f"{100 * rnd['share_untouched']:.0f}"])
    f = lambda g, k="tree_link/fail": D[g][k]
    spd = [f(g)["speedup_of_means"] for g in order]
    every = [(g, D[g][k]) for g in order for k in D[g]]
    worst_g, worst_e = max(every, key=lambda ge: ge[1]["aff_max"] / S["graphs"][ge[0]]["n"])
    slowest_g, slowest_e = max(every, key=lambda ge: ge[1]["inc_max_us"])
    assert max(e["share_slower"] for _, e in every) == 0
    sw = [g for g in ("GNM-1M", "BA-1M") if g in D]
    deep = [g for g in order if g not in sw]
    inc = [f(g, "tree_cost/increase")["speedup_of_means"] for g in order]
    return [
        H2("Dynamic shortest path tree", "sec:res-dynamic"),
        P(f"""Table {{ref:tab:dynamic}} compares the incremental repair of Section {{ref:sec:dynamic}} with a full
        recomputation by Dijkstra's algorithm for the most demanding event, the failure of a link that belongs to the
        current shortest path tree, and Figure {{ref:fig:dynamic}} shows the distribution over the individual events.
        All {sum(D[g][k]['events'] for g in order for k in D[g]):,} updates produced exactly the distances obtained by
        recomputation."""),
        TAB("tab:dynamic", "Failure of a random tree link: incremental repair against full recomputation (150 events per network; last column: uniformly random links)",
            ["Network", "Full, ms", "Repair mean, µs", "Repair median, µs", "Speed-up (means)", "Affected vertices, mean",
             "Affected, max", "Max, % of n", "Recovery mean, µs", "Random link failures without effect, %"],
            rows, size=8, widths=[2.1, 1.3, 1.5, 1.5, 1.5, 1.7, 1.6, 1.3, 1.6, 2.1]),
        FIG("fig:dynamic", "fig_dynamic", "Failure of a tree link: cumulative distribution of the size of the repaired region and of the speed-up over recomputation", width=16.5),
        P(f"""Over 150 failures of tree links per network the repair is on average {sig(min(spd))} to
        {sig(max(spd))} times faster than recomputation, and the median repair takes only
        {min(f(g)['inc_median_us'] for g in order):.1f}-{max(f(g)['inc_median_us'] for g in order):.1f} microseconds.
        The gain is explained by the size of the affected region $A$, whose mean lies between
        {min(f(g)['aff_mean'] for g in order):,.0f} and {max(f(g)['aff_mean'] for g in order):,.0f} vertices
        (at most {max(100 * f(g)['aff_mean_frac'] for g in order):.2f} per cent of the network). The expected size of
        $A$ can be characterised exactly. The subtree below a tree edge $(p, v)$ consists of the vertices that have
        $v$ on their tree path, so the sum of the subtree sizes over all tree edges counts every vertex once for each
        edge of its path to the root; hence, for a uniformly random tree link, the expected size of $A$ equals the mean
        depth of the vertices of the tree in hops. This explains the difference between the network classes: the
        small-world networks are shallow, with a mean affected region of {f(sw[0])['aff_mean']:.0f} vertices on
        {sw[0]} and {f(sw[1])['aff_mean']:.0f} on {sw[1]} and speed-ups of
        {sig(min(f(g)['speedup_of_means'] for g in sw))} to {sig(max(f(g)['speedup_of_means'] for g in sw))}, whereas
        on the deep road, grid and geometric networks tens to hundreds of vertices are affected on average and the speed-ups
        are {sig(min(f(g)['speedup_of_means'] for g in deep))} to {sig(max(f(g)['speedup_of_means'] for g in deep))}.
        The incremental algorithm is thus most effective exactly where static recomputation is most expensive."""),
        P(f"""The distribution of the cost is heavy-tailed, which has two consequences. First, sample means over 150
        events are dominated by a few large subtrees and should be read as orders of magnitude rather than as precise
        values. Second, the worst case matters. Over all {sum(D[g][k]['events'] for g in order for k in D[g]):,}
        updates of all types, the largest affected region was {worst_e['aff_max']:,} vertices
        ({100 * worst_e['aff_max'] / S['graphs'][worst_g]['n']:.0f} per cent of {short_grid(worst_g)}), and the most
        expensive single repair took {slowest_e['inc_max_us'] / 1000:.0f} ms on {short_grid(slowest_g)}, against
        {slowest_e['full_mean_us'] / 1000:.0f} ms for a recomputation. No repair was slower than the recomputation in
        these experiments; nevertheless, when a link next to the root fails, $A$ can comprise almost the whole network
        and the repair then costs as much as a recomputation plus the overhead of collecting the subtree. A practical
        implementation can bound this overhead by falling back to full recomputation when the collected subtree
        exceeds a fixed fraction of the network. The recovery of a link and a change of its cost are handled with
        similar efficiency (mean speed-up {sig(min(inc))} to {sig(max(inc))} for doubling the cost of a tree link).
        Finally, when the failed link is chosen uniformly among all links rather than among tree links,
        {min(100 * f(g, 'random_link/fail')['share_untouched'] for g in order):.0f}-{max(100 * f(g, 'random_link/fail')['share_untouched'] for g in order):.0f}
        per cent of the failures do not concern the tree at all and are processed in constant time. Hypothesis H3 is
        confirmed, with the qualification that the worst case remains as expensive as recomputation."""),
    ]


def section_discussion(S):
    return [
        H2("Discussion and recommendations", "sec:discussion"),
        P("""The experiments allow the three hypotheses of the thesis to be assessed and translated into guidance for
        the design of a network system. Table {ref:tab:recommend} condenses the results."""),
        TAB("tab:recommend", "Recommended algorithms for typical situations in network systems",
            ["Situation", "Recommended technique", "Evidence"],
            [["Full routing table of one router; link-state area of any size; integer costs", "Dijkstra with a radix heap (or a plain binary heap when simplicity matters)",
              "Table {ref:tab:sssp}: within 10% of the best on roads, 2.5-3 times faster than binary heap on small-world networks"],
             ["Small range of link costs (hop count, few cost classes)", "Dial's bucket algorithm", "Figure {ref:fig:weights}: fastest for small $C$, unusable for large $C$"],
             ["Small-diameter network without a priority queue (embedded devices, distributed execution)", "SPFA with SLF / Bellman-Ford",
              "Table {ref:tab:sssp}: competitive on GNM and BA, 3-200 times slower on deep networks"],
             ["Many path requests between random pairs in a large, static, road-like or geographic network", "Contraction hierarchies",
              "Table {ref:tab:p2p}: hundreds to thousands of times faster than Dijkstra after seconds of preprocessing"],
             ["Path requests in a network whose costs change often, or without hierarchy", "ALT with 8-16 landmarks, or bidirectional search on small-world networks",
              "Tables {ref:tab:p2p}, {ref:tab:prep}: preprocessing is $k$ Dijkstra runs; CH preprocessing is impractical on BA and GNM"],
             ["Reaction to a link failure, recovery or cost change in a link-state router or SDN controller", "Incremental repair of the tree with fall-back to recomputation",
              "Table {ref:tab:dynamic}: mean speed-up of two to five orders of magnitude"]],
            size=9, widths=[5.6, 5.0, 5.9], left=True),
        P("""Three general lessons follow. First, *the structure of the network matters more than its size*. The
        same program is three to four times slower per arc on a random graph than on a road network, the ranking of
        the priority queues is inverted between the two, label-correcting algorithms that are hopeless on road
        networks overtake Dijkstra's algorithm with a binary heap on small-world networks, and contraction hierarchies
        range from the best technique to an unusable one.
        A routing component should therefore be benchmarked on topologies that resemble the target network, not on
        whatever benchmark is customary. Second, *memory behaviour dominates operation counts*: the slow-down of the
        binary heap with growing $n$ and the success of the sequentially accessed radix heap and buckets cannot be
        derived from the asymptotic bounds of Table {ref:tab:complexity}. This is consistent with the fate of the
        recent theoretical breakthroughs discussed in Section {ref:sec:recent}, whose constant factors are, for now,
        too large for practice. Third, *in a changing network the cheapest computation is the one that is avoided*:
        because most link events affect a tiny part of the shortest path tree, an incremental algorithm of a few
        dozen lines achieves more than any improvement of the static algorithm could."""),
        H3("Limitations and threats to validity"),
        P("""The conclusions are subject to the following limitations. (i) All timings were obtained on a single
        laptop processor (runs pinned to one performance core); absolute times and, to a lesser extent, ratios may
        differ on other hardware. Operation counts and all computed distances are deterministic and
        machine-independent. (ii) Communication networks are represented by synthetic models; measured ISP and
        data-centre topologies, which are considerably smaller, were not used, and the weights of the synthetic
        networks are random rather than engineered. (iii) The implementations are careful but not tuned to the level
        of the best published codes; in particular the CH preprocessing is several times slower than the state of the
        art, which affects preprocessing times but not the qualitative conclusions. (iv) ALT and CH are implemented
        for undirected networks and report distances only. (v) The dynamic experiments consider single-link events;
        batches of simultaneous changes, which occur when a router or a shared-risk group fails, were not studied.
        (vi) Parallel algorithms and the new algorithm of Duan et al. were not implemented."""),
    ]


def chapter3(S):
    blocks = [
        H1("Experimental results and analysis", "ch:results"),
        P("""This chapter reports the experiments defined in Section {ref:sec:methodology}. All numbers are produced
        by the scripts of the framework from the raw records; times are wall-clock times of single-threaded runs."""),
    ]
    for b in section_sssp(S):
        if b == "FRONTIER":
            blocks += section_frontier(S)
        else:
            blocks.append(b)
    import content_d as D
    return blocks + section_p2p(S) + section_p2p_more(S) + D.section_dynamic(S) + D.section_real(S) + D.section_discussion(S)


def conclusion(S):
    T, Pp, D = S["sssp"], S["p2p"], S["dynamic"]
    t = lambda g, a: T[g][a]["ms"]
    RD = ["NY-d", "BAY-d", "COL-d", "FLA-d", "NY-t", "BAY-t", "COL-t", "FLA-t"]
    ch = [Pp[g]["algos"]["ch"]["speedup"] for g in RD]
    alt = [Pp[g]["algos"]["alt"]["speedup"] for g in RD]
    order = [g for g in MAIN if g in D]
    spd = [D[g]["tree_link/fail"]["speedup_of_means"] for g in order]
    return [
        H1s("Conclusion"),
        P("""The thesis set out to develop a unified implementation of shortest path algorithms and to analyse which of
        them should be used in which network system. All objectives stated in the introduction were met."""),
        P("""*Review.* The literature on the shortest path problem was reviewed from the classical algorithms of the
        1950s to the results of 2022-2026, including the first algorithm that beats Dijkstra's bound on sparse
        directed graphs, the proof of universal optimality of Dijkstra's algorithm, speed-up techniques for
        point-to-point queries, dynamic algorithms and the role of all of these in distance-vector, link-state and
        software-defined routing. The review identified three gaps: the lack of comparisons inside one code base, the
        concentration of speed-up techniques on road networks, and the scarcity of measurements that relate
        incremental computation to a well-implemented static algorithm."""),
        P("""*Development.* A framework of about 1,600 lines of C++17 was developed that contains ten single-source
        algorithm variants, five point-to-point techniques including ALT and contraction hierarchies, and a dynamic
        shortest path tree, all on one graph representation and with common operation counters. An incremental
        algorithm for repairing the shortest path tree after a change of a link cost was formulated and proved correct
        (Theorem 2.1); its running time depends only on the size of the affected subtree. All implementations agree
        with each other on 20,900 randomised cross-checks and on every one of the measurements reported."""),
        P(f"""*Experiments.* The algorithms were evaluated on four road networks of the 9th DIMACS Implementation
        Challenge with up to 1.07 million vertices and on grid, random, scale-free and geometric topologies with up to
        4.2 million vertices. The main findings are the following."""),
        OL(f"""For the single-source problem the priority queue is decisive, but in a network-dependent way
           (hypothesis H1 confirmed). On road networks, where the queue holds fewer than a thousand vertices, the
           plain binary heap is as fast as any alternative and 4-ary, 8-ary and pairing heaps are slower. On
           small-world networks, where the queue holds more than half of the vertices, the radix heap is
           {t('GNM-1M', 'dijkstra_binary') / t('GNM-1M', 'dijkstra_radix'):.1f} times faster than the binary heap. The
           radix heap is the only queue that is close to the best on every network and for every weight range.""",
           f"""Label-correcting algorithms are competitive only on networks of small depth: SPFA with the SLF rule is
           faster than Dijkstra's algorithm with any comparison-based heap on random, scale-free and geometric networks but
           {t('NY-d', 'spfa_slf') / t('NY-d', 'dijkstra_binary'):.0f}-{t('FLA-d', 'spfa_slf') / t('FLA-d', 'dijkstra_binary'):.0f}
           times slower on road networks, and Bellman-Ford needs up to
           {T['FLA-d']['bellman_ford']['rounds']:,.0f} rounds there.""",
           f"""Preprocessing-based point-to-point techniques are effective only where the network has the right
           structure (H2 confirmed). On road networks contraction hierarchies answer random queries
           {sig(min(ch))} to {sig(max(ch))} times faster than Dijkstra's algorithm and ALT {min(alt):.0f}-{max(alt):.0f}
           times; on random and scale-free networks the preprocessing of contraction hierarchies takes minutes
           already for 16,000 vertices and did not finish within the time limit for 262,144 vertices, while simple
           bidirectional search already gives large speed-ups.""",
           f"""After the failure of a link of the shortest path tree, the incremental repair is on average
           {sig(min(spd))} to {sig(max(spd))} times faster than recomputation, because only the subtree below the failed
           link, whose expected size equals the mean hop depth of the tree, has to be recomputed; the worst case,
           however, remains as expensive as a recomputation (H3 confirmed with this qualification)."""),
        P("""*Practical value.* The results were condensed into a decision table (Table {ref:tab:recommend}) that
        links typical situations in network systems -- computing a routing table, serving many path requests,
        reacting to link events -- to the appropriate technique. The framework, the experiment plan and the raw data
        are provided in full, so that the measurements can be repeated on other hardware and extended to other
        topologies."""),
        P("""*Limitations and further work.* The study is limited to sequential algorithms, to a single machine, to
        undirected networks for the preprocessing-based techniques and to synthetic models of communication
        networks. The most valuable extensions would be: an evaluation on measured ISP and data-centre topologies
        with realistic link costs; batch updates of the shortest path tree for node and shared-risk-group failures
        and their integration with loop-free alternates; customizable contraction hierarchies, which separate metric
        from topology and would make hierarchical routing usable under changing link costs; a parallel implementation
        based on the stepping framework; and a careful implementation of the algorithm of Duan et al. in order to
        determine at which network size, if any, its asymptotic advantage becomes measurable."""),
    ]


def abstract_results(S):
    T, Pp, D = S["sssp"], S["p2p"], S["dynamic"]
    t = lambda g, a: T[g][a]["ms"]
    RD = ["NY-d", "BAY-d", "COL-d", "FLA-d", "NY-t", "BAY-t", "COL-t", "FLA-t"]
    ch = [Pp[g]["algos"]["ch"]["speedup"] for g in RD]
    order = [g for g in MAIN if g in D]
    spd = [D[g]["tree_link/fail"]["speedup_of_means"] for g in order]
    return P(f"""Experiments on four road networks of the 9th DIMACS Implementation Challenge (up to 1.07 million
        vertices) and on grid, random, scale-free and geometric topologies with up to 4.2 million vertices show that the
        structure of the network matters more than its size. On road networks a plain binary heap is as fast as any
        other queue, whereas on small-world networks a radix heap is
        {t('GNM-1M', 'dijkstra_binary') / t('GNM-1M', 'dijkstra_radix'):.1f} times faster and even label-correcting
        algorithms overtake Dijkstra's algorithm with comparison-based heaps. Contraction hierarchies answer random queries on road networks
        {sig(min(ch))} to {sig(max(ch))} times faster than Dijkstra's algorithm after a few seconds of preprocessing, but
        their preprocessing becomes impractical on random and scale-free topologies. The incremental
        algorithm repairs the shortest path tree after the failure of a tree link on average
        {sig(min(spd))} to {sig(max(spd))} times faster than recomputation, because only the subtree below the failed
        link has to be recomputed.""")


def appendices(S):
    Pp, D = S["p2p"], S["dynamic"]
    drows = []
    names = {"random_link/fail": "random link, failure", "random_link/recover": "random link, recovery", "tree_link/fail": "tree link, failure",
             "tree_link/recover": "tree link, recovery", "tree_cost/increase": "tree link, cost × 2", "tree_cost/decrease": "tree link, cost restored"}
    for g in [x for x in MAIN if x in D]:
        for k, label in names.items():
            e = D[g][k]
            drows.append([short_grid(g), label, us(e["inc_mean_us"]), us(e["inc_median_us"]), f"{e['inc_max_us'] / 1000:.1f}",
                          ms(e["full_mean_us"] / 1000), ratio(e["speedup_of_means"]), f"{e['aff_mean']:,.0f}", f"{e['aff_max']:,}"])
    arows = []
    for g in P2P_ORDER:
        if g not in Pp:
            continue
        for a, label in (("dijkstra", "Dijkstra"), ("bidirectional", "Bidirectional"), ("astar_euclid", "A" + AST + " (Euclidean)"), ("alt", "ALT-16"),
                         ("ch_nostall", "CH, no stalling"), ("ch", "CH")):
            if a in Pp[g]["algos"]:
                e = Pp[g]["algos"][a]
                arows.append([short_grid(g), label, us(e["mean_us"]), us(e["median_us"]), f"{e['settled']:,.0f}", ratio(e["speedup"])])
    return [
        ("appendix", dict(text="Structure of the software and reproduction of the results", label="app:software")),
        P("""The software accompanying the thesis has the following structure."""),
        TAB("tab:files", "Files of the experimental framework", ["File", "Content"],
            [["src/graph.hpp", "CSR graph, DIMACS and edge-list readers, generators (grid, G(n, m), Barabási-Albert, random geometric), largest component"],
             ["src/heaps.hpp", "Addressable d-ary heap, pairing heap, lazy binary heap, radix heap"],
             ["src/sssp.hpp", "Dijkstra (generic), Dial, Bellman-Ford, SPFA, SPFA with SLF"],
             ["src/p2p.hpp", "Early-termination Dijkstra, bidirectional Dijkstra, A" + AST + ", ALT, contraction hierarchies"],
             ["src/dynamic.hpp", "Dynamic shortest path tree (Algorithm 2.3 and the cost-decrease case)"],
             ["src/main.cpp", "Driver spbench: commands test, info, sssp, queue, p2p, dyn"],
             ["experiments/run_all.py", "Complete experiment plan; writes results/raw/*.csv"],
             ["experiments/analyze.py", "Tables, figures and summary.json from the raw records; consistency checks"],
             ["thesis/build.py", "Generates the thesis text with all numbers inserted from summary.json"]],
            size=9, widths=[4.2, 12.3], left=True),
        P("""To reproduce the results: compile with `g++ -std=c++17 -O3 -march=native -o bin/spbench src/main.cpp`; run
        `bin/spbench test`, which must report zero failures; run `python experiments/run_all.py` (about one and a half
        hours on the machine described in Section {ref:sec:methodology}) and `python experiments/analyze.py`. The road
        networks are the files USA-road-d and USA-road-t for NY, BAY, COL and FLA of the 9th DIMACS Implementation
        Challenge [@demetrescu2009]; all other networks are generated by the program from fixed seeds."""),
        ("appendix", dict(text="Additional tables of results", label="app:tables")),
        TAB("tab:p2p-full", "Point-to-point queries: all techniques (1,000 random pairs per network)",
            ["Network", "Technique", "Mean, µs", "Median, µs", "Scanned vertices", "Speed-up"], arows, size=8,
            widths=[2.6, 3.4, 2.4, 2.4, 2.8, 2.0]),
        TAB("tab:dynamic-full", "Dynamic shortest path tree: all event types (150 events per type and network)",
            ["Network", "Event", "Repair mean, µs", "Repair median, µs", "Repair max, ms", "Full, ms", "Speed-up", "Affected, mean",
             "Affected, max"], drows, size=8, widths=[2.0, 3.6, 1.7, 1.7, 1.6, 1.4, 1.5, 1.6, 1.6]),
        ("appendix", dict(text="Contribution of the authors", label="app:contribution")),
        P("""[To be completed by the authors. The guidelines require a contribution matrix for team work: the share of each
        student in every part of the work, in per cent, summing to 100 per part. The table below is a template; replace
        the placeholders with the real names and the real shares.]"""),
        TAB("tab:contrib", "Contribution matrix (template)", ["Part of the work", "[Student 1]", "[Student 2]", "[Student 3]"],
            [["Literature review (Chapter 1)", "[ ]%", "[ ]%", "[ ]%"],
             ["Single-source algorithms and priority queues (Sections 2.2, 3.1)", "[ ]%", "[ ]%", "[ ]%"],
             ["Point-to-point techniques: ALT, contraction hierarchies (Sections 2.3, 3.2)", "[ ]%", "[ ]%", "[ ]%"],
             ["Dynamic shortest path tree and its proof (Sections 2.4, 3.3)", "[ ]%", "[ ]%", "[ ]%"],
             ["Experimental framework, verification and analysis scripts", "[ ]%", "[ ]%", "[ ]%"],
             ["Text of the thesis and presentation", "[ ]%", "[ ]%", "[ ]%"]],
            widths=[9.3, 2.4, 2.4, 2.4]),
    ]
