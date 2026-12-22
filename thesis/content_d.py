"""Thesis content, part D (revision after internal review): dynamic tree on a large sample and exactly,
measured Internet topologies, discussion, conclusion, abstract, appendices. Numbers come from results/summary.json."""
from content_a import AST, FIG, H1s, H2, H3, OL, P, TAB, UL
from content_c import MAIN, P2P_ORDER, ROADS, SSSP_ROWS, ms, ratio, short_grid, sig, us

DYN = MAIN + ["SKITTER"]
ROAD8 = ["NY-d", "BAY-d", "COL-d", "FLA-d", "NY-t", "BAY-t", "COL-t", "FLA-t"]


def pct(x, digits=2):
    return f"{100 * x:.{digits}f}"


def ci(c):
    return f"{sig(c[0])}\u2013{sig(c[1])}"


# ------------------------------------------------------------------------------------------ 3.3 dynamic tree
def section_dynamic(S):
    DL, SB, G = S["dynamic_large"], S["subtree"], S["graphs"]
    order = [g for g in DYN if g in DL]
    rows = []
    for g in order:
        d = DL[g]
        rows.append([short_grid(g), ms(d["full_median_us"] / 1000), ms(d["best_static_ms"]) if d["best_static_ms"] else "\u2013", us(d["fail_mean_us"]),
                     us(d["fail_median_us"]), ms(d["fail_max_us"] / 1000), f"{d['aff_mean']:,.0f}", f"{SB[g]['mean_subtree']:,.0f}",
                     f"{sig(d['speedup'])} ({ci(d['speedup_ci'])})", sig(d["speedup_best_static"]) if d["speedup_best_static"] else "\u2013"])
    xrows = []
    for g in [x for x in DYN + ["CAIDA-AS"] if x in SB]:
        e = SB[g]
        xrows.append([short_grid(g), f"{G[g]['n']:,}", f"{e['mean_subtree']:,.1f}", f"{e['min_mean']:,.0f}\u2013{e['max_mean']:,.0f}", pct(e["mean_frac"], 4),
                      f"{e['p50']:,.0f}", f"{e['p90']:,.0f}", f"{e['p99']:,.0f}", f"{e['p999']:,.0f}", f"{e['max']:,.0f}"])
    sw = [g for g in ("GNM-1M", "BA-1M", "SKITTER") if g in DL]
    deep = [g for g in order if g not in sw]
    sp = lambda g: DL[g]["speedup"]
    spb = lambda g: DL[g]["speedup_best_static"]
    exact = lambda g: SB[g]["mean_subtree"]
    verified = sum(DL[g]["verified"] for g in order) * 2
    worst = max(order, key=lambda g: DL[g]["fail_max_us"] / DL[g]["full_median_us"])
    slower = max(DL[g]["share_slower"] for g in order)
    be = {g: DL[g]["us_per_vertex_full"] / DL[g]["us_per_affected"] for g in order}
    untouched = {g: 1 - (G[g]["n"] - 1) / (G[g]["m"] / 2) for g in order}
    sc = S["scale"]
    small = {fam: sc[fam]["dijkstra_binary"][min(sc[fam]["dijkstra_binary"], key=int)]["ms"] for fam in ("gnm", "grid", "rgg")}
    ratio_bias = [DL[g]["aff_mean"] / exact(g) for g in order]
    old = S.get("dynamic", {})
    old_new = [old[g]["tree_link/fail"]["speedup_of_means"] / DL[g]["speedup"] for g in order if g in old] or [1.0]
    return [
        H2("Dynamic shortest path tree", "sec:res-dynamic"),
        P(f"""The repair algorithm of Section {{ref:sec:dynamic}} was examined in two complementary ways: exactly, by computing
        the size of the discarded subtree for every link of the tree (Table {{ref:tab:subtree}}), and by timing 3,000
        failures of random tree links per network (Table {{ref:tab:dynamic}}, Figure {{ref:fig:dynamic}}). All
        {verified:,} repairs that were compared with a recomputation gave identical distances."""),
        H3("Exact size of the affected region"),
        TAB("tab:subtree", "Number of labels discarded after the failure of a tree link: exact distribution over all tree links (10 roots per network; the mean equals the mean depth of the tree, Proposition 2.3)",
            ["Network", "Vertices", "Mean", "Mean, range over roots", "Mean, % of n", "Median", "90th pct.", "99th pct.", "99.9th pct.", "Maximum"],
            xrows, size=8, widths=[2.2, 1.8, 1.3, 2.0, 1.4, 1.3, 1.4, 1.5, 1.6, 1.8]),
        P(f"""Proposition 2.3 was confirmed numerically: for every root the mean subtree size and the mean depth of the
        tree, computed independently, coincide. The expected affected region is between {min(exact(g) for g in SB):.1f}
        vertices ({min(SB, key=exact)}) and {max(exact(g) for g in SB):,.0f} vertices ({max(SB, key=exact)}), which
        is never more than {max(100 * SB[g]['mean_frac'] for g in SB):.2f} per cent of the network. The depth that
        matters is the depth of the weighted shortest path tree, not the number of hops of the unweighted graph: on
        GNM-1M the tree has a mean depth of {exact('GNM-1M'):.1f} links although no vertex is more than
        {G['GNM-1M']['hops']} hops away from the peripheral vertex of Table {{ref:tab:graphs}}. The distribution is
        extremely skewed. Half of all tree links have at most {max(SB[g]['p50'] for g in SB):.0f} vertices below them
        and nine in ten at most {max(SB[g]['p90'] for g in SB):.0f}, but one link in a thousand carries
        {min(SB[g]['p999'] for g in SB):,.0f} to {max(SB[g]['p999'] for g in SB):,.0f} vertices, and on most networks
        some root has a link that carries the whole tree."""),
        H3("Measured repair times"),
        TAB("tab:dynamic", "Failure of a random tree link, 3,000 events per network: repair against recomputation. Speed-up = median time of a recomputation with the same heap divided by the mean repair time, with 95% bootstrap interval; last column: the same against the fastest static algorithm of Table 3.1",
            ["Network", "Recomp., ms", "Fastest static, ms", "Repair mean, \u00b5s", "Repair median, \u00b5s", "Repair max, ms", "Discarded, sample mean",
             "Discarded, exact mean", "Speed-up (95% CI)", "Speed-up vs fastest static"],
            rows, size=8, widths=[1.9, 1.3, 1.4, 1.4, 1.5, 1.4, 1.6, 1.6, 2.6, 1.8]),
        FIG("fig:dynamic", "fig_dynamic", "Failure of a tree link, 3,000 events per network: cumulative distribution of the size of the repaired region and of the speed-up over recomputation", width=16.5),
        P(f"""The mean repair is {sig(min(sp(g) for g in order))} to {sig(max(sp(g) for g in order))} times faster than a
        recomputation with the same priority queue: {sig(min(sp(g) for g in deep))} to {sig(max(sp(g) for g in deep))}
        times on the deep road, grid and geometric networks and {sig(min(sp(g) for g in sw))} to
        {sig(max(sp(g) for g in sw))} times on the networks of small depth, where on average only about a dozen labels
        are discarded. Measured against the fastest static algorithm for the respective network, which is the fair
        baseline for a router that could choose its SPF implementation freely, the factors are
        {sig(min(spb(g) for g in order if spb(g)))} to {sig(max(spb(g) for g in order if spb(g)))}. The median repair
        takes {min(DL[g]['fail_median_us'] for g in order):.1f}-{max(DL[g]['fail_median_us'] for g in order):.1f}
        microseconds, close to the resolution of the clock. Because the mean is dominated by rare large subtrees, the
        confidence intervals are wide, and the sample mean of the discarded labels still deviates from the exact
        expectation by factors between {min(ratio_bias):.2f} and {max(ratio_bias):.2f}. An earlier experiment with only 150
        events per network (Appendix B) was unreliable for the same reason: its speed-ups differ from those of the
        large sample by factors between {min(old_new):.1f} and {max(old_new):.1f}, too large on some networks and too
        small on others. Statements about the average repair cost therefore need the exact distribution or thousands
        of events."""),
        P(f"""The worst case is real, although it is rare. {("No repair among the 27,000 was slower than a recomputation, but" if slower == 0 else f"In {pct(slower)} per cent of the events on the least favourable network the repair was slower than a recomputation, and")}
        the most expensive repair relative to its baseline occurred on {short_grid(worst)}: {DL[worst]['aff_max']:,} labels,
        {100 * DL[worst]['aff_max_frac']:.0f} per cent of the network, were discarded and the repair took
        {DL[worst]['fail_max_us'] / 1000:.0f} ms against {DL[worst]['full_median_us'] / 1000:.0f} ms for a recomputation.
        Per discarded label the repair costs {min(1 / be[g] for g in order):.1f} to {max(1 / be[g] for g in order):.1f}
        times as much as a recomputation costs per vertex, so the repair stops paying off only when the subtree exceeds roughly
        {100 * min(be.values()):.0f}-{100 * min(1.0, max(be.values())):.0f} per cent of the network, which Table {{ref:tab:subtree}} shows to be
        possible for links next to the root; an implementation should count the subtree while collecting it and fall
        back to recomputation beyond such a threshold. A failed
        link that is not in the tree needs no work at all; for a uniformly random link this is the case with
        probability $1 - (n - 1)/(m/2)$, i.e. {100 * min(untouched.values()):.0f} to {100 * max(untouched.values()):.0f}
        per cent on the networks studied."""),
        P(f"""Hypothesis H3 is confirmed for the average case, in the sense of a ratio of mean times, and with two
        qualifications. The worst case is as expensive as a recomputation. And the absolute gain depends on the size
        of the network: for the 4,096-vertex instances of Section {{ref:sec:res-sssp}}, which are closer to the size of
        a real routing area, a complete recomputation already takes only
        {min(small.values()):.1f}-{max(small.values()):.1f} ms, so incremental repair matters mainly for very large
        areas, for computations that are repeated for many roots (loop-free alternates, all-pairs tables in a
        controller) and inside optimisation loops over link weights."""),
    ]


# ------------------------------------------------------------------------------------------ 3.4 measured Internet topologies
def section_real(S):
    T, Q, Pp, G, DL, SB = S["sssp"], S["queue"], S["p2p"], S["graphs"], S["dynamic_large"], S["subtree"]
    if "SKITTER" not in T:
        return []
    sk = T["SKITTER"]
    base = sk["dijkstra_binary"]["ms"]
    rows = [[label, ms(sk[a]["ms"]), f"{sk[a]['ms'] / base:.2f}"] for a, label in SSSP_ROWS if a in sk]
    prow = []
    for g in ("CAIDA-AS", "SKITTER"):
        if g not in Pp:
            continue
        a, pr = Pp[g]["algos"], Pp[g]["prep"]
        if "ch" in pr:
            chtxt = f"{pr['ch']['seconds']:.0f} s, speed-up {sig(a['ch']['speedup'])}"
        else:
            c = pr["ch_timeout"]
            chtxt = (f"limit of {c['seconds']:.0f} s reached during the initial ordering" if c["bytes"] == 0 else
                     f"limit of {c['seconds']:.0f} s reached with {pct(c['bytes'] / G[g]['n'], 0)}% of vertices contracted")
        prow.append([g, f"{G[g]['n']:,}", ms(a["dijkstra"]["mean_us"] / 1000), f"{a['dijkstra']['settled']:,.0f}", f"{a['bidirectional']['speedup']:.1f}",
                     f"{a['bidirectional']['settled']:,.0f}", f"{a['alt']['speedup']:.1f}", f"{a['alt']['settled']:,.0f}", chtxt])
    sp = lambda g, al: Pp[g]["algos"][al]["speedup"]
    gnm = T["GNM-1M"]
    out = [
        H2("Measured Internet topologies", "sec:res-real"),
        P(f"""The synthetic small-diameter networks were chosen as models of communication networks. To check that the
        conclusions drawn from them carry over, the experiments were repeated on two measured topologies of the
        Internet: SKITTER ({G['SKITTER']['n'] / 1e6:.2f} million routers, {G['SKITTER']['m'] / 2e6:.1f} million links,
        maximum degree {G['SKITTER']['maxdeg']:,}) and CAIDA-AS ({G['CAIDA-AS']['n']:,} autonomous systems). The
        topologies are real; the link costs are random, as for the synthetic networks."""),
        TAB("tab:real-sssp", "Single-source shortest paths on SKITTER: median running time (10 sources)",
            ["Algorithm", "Time, ms", "Relative to binary heap"], rows, widths=[6.0, 3.0, 4.5]),
        P(f"""Table {{ref:tab:real-sssp}} shows the pattern predicted by the random and scale-free models. The queue of
        Dijkstra's algorithm grows to {100 * Q['SKITTER']['peak_frac']:.0f} per cent of all vertices
        (GNM-1M: {100 * Q['GNM-1M']['peak_frac']:.0f}, BA-1M: {100 * Q['BA-1M']['peak_frac']:.0f}). The integer queues
        are far ahead: the radix heap is {base / sk['dijkstra_radix']['ms']:.1f} times and Dial's algorithm
        {base / sk['dial']['ms']:.1f} times faster than the binary heap (GNM-1M:
        {gnm['dijkstra_binary']['ms'] / gnm['dijkstra_radix']['ms']:.1f} and
        {gnm['dijkstra_binary']['ms'] / gnm['dial']['ms']:.1f}); the 8-ary heap gains
        {100 * (1 - sk['dijkstra_8ary']['ms'] / base):.0f} per cent and the pairing heap is
        {sk['dijkstra_pairing']['ms'] / base:.1f} times slower. SPFA with the SLF rule
        ({ms(sk['spfa_slf']['ms'])} ms) again beats every comparison-based variant of Dijkstra's algorithm, and
        Bellman-Ford terminates after {sk['bellman_ford']['rounds']:.0f} rounds on average and needs
        {sk['bellman_ford']['ms'] / base:.1f} times the time of the binary heap."""),
    ]
    if prow:
        out += [
            TAB("tab:real-p2p", "Point-to-point queries on the measured topologies (CAIDA-AS: 1,000 random pairs, SKITTER: 200): mean time of Dijkstra's algorithm, speed-ups and mean numbers of scanned vertices",
                ["Network", "Vertices", "Dijkstra, ms", "Scanned", "Bidir., speed-up", "Scanned", "ALT-16, speed-up", "Scanned", "Contraction hierarchy"],
                prow, size=8, widths=[1.9, 1.6, 1.5, 1.6, 1.5, 1.4, 1.5, 1.4, 4.1]),
            P(f"""For point-to-point queries (Table {{ref:tab:real-p2p}}) the measured topologies agree with the
            small-diameter models in one respect and differ in another. The preprocessing of the contraction hierarchy does not finish within its time
            limit on either network, not even on the {G['CAIDA-AS']['n']:,} vertices of CAIDA-AS. ALT with
            16 landmarks gives speed-ups of {sp('CAIDA-AS', 'alt'):.0f} and {sp('SKITTER', 'alt'):.0f}. Bidirectional
            search, however, gains only a factor of {sp('CAIDA-AS', 'bidirectional'):.1f} and
            {sp('SKITTER', 'bidirectional'):.1f}, far less than on the random and scale-free models
            ({sp('GNM-256k', 'bidirectional'):.0f} and {sp('BA-256k', 'bidirectional'):.0f} on GNM-256k and BA-256k):
            in the measured topologies both searches soon reach hubs with thousands of links, after which each of them
            covers a large part of the network. On this point the models are too optimistic."""),
        ]
    if "SKITTER" in DL:
        d = DL["SKITTER"]
        out.append(P(f"""The shortest path trees of both topologies are shallow: the expected number of labels discarded
        after the failure of a tree link is {SB['SKITTER']['mean_subtree']:.1f} on SKITTER and
        {SB['CAIDA-AS']['mean_subtree']:.1f} on CAIDA-AS (Table {{ref:tab:subtree}}). Accordingly the mean repair on
        SKITTER takes {us(d['fail_mean_us'])} microseconds against {d['full_median_us'] / 1e6:.1f} s for a
        recomputation (Table {{ref:tab:dynamic}}). For single-source computation and for the repair of the tree, the random and
        scale-free models are thus adequate stand-ins for the topology of the Internet; for bidirectional search they
        are not. Whether these observations remain true with realistic, engineered link costs was not examined."""))
    return out


# ------------------------------------------------------------------------------------------ 3.5 discussion
def section_discussion(S):
    T, Pp, DL, SE = S["sssp"], S["p2p"], S["dynamic_large"], S.get("seeds", {})
    t = lambda g, a: T[g][a]["ms"]
    queues = [a for a, _ in SSSP_ROWS[:7]]
    spread = lambda g: max(t(g, a) for a in queues) / min(t(g, a) for a in queues)
    fam_spread = lambda g: max(t(g, a) for a, _ in SSSP_ROWS) / min(t(g, a) for a, _ in SSSP_ROWS)
    seedtxt = ""
    if SE:
        rr = {fam: [d["dijkstra_binary"] / d["dijkstra_radix"] for d in fs.values() if "dijkstra_radix" in d] for fam, fs in SE.items()}
        seedtxt = (" Three instances of every synthetic family (different seeds) were compared: the ratio between binary heap and radix heap varies between "
                   + "; ".join(f"{min(v):.1f} and {max(v):.1f} on {fam.upper()}" for fam, v in rr.items() if v) + ", so the qualitative ranking does not depend on the instance.")
    order = [g for g in DYN if g in DL]
    return [
        H2("Discussion and recommendations", "sec:discussion"),
        H3("The hypotheses"),
        P(f"""*H1 (priority queues)* is confirmed only in part. The ranking of the queues does depend on the structure of
        the network, and on networks of small diameter the choice of the queue changes the running time
        {spread('GNM-1M'):.1f}-fold (GNM-1M), which is comparable to the {fam_spread('GNM-1M'):.1f}-fold spread over all
        ten algorithms. On road networks, however, the queues differ at most {spread('FLA-d'):.1f}-fold (FLA-d), far
        less than the algorithm families ({fam_spread('FLA-d'):.0f}-fold), and the three fastest queues lie within the
        variation between sources.{seedtxt}"""),
        P(f"""*H2 (preprocessing)* is supported. On road-like networks the speed-ups reach two to four orders of magnitude.
        On random, scale-free and measured Internet topologies the contraction hierarchy implemented here could not be
        built in reasonable time, in agreement with the theory of highway dimension [@abraham2016] and with earlier
        observations [@sommer2014]; since this implementation is not tuned, the result shows that the technique is not
        robust across network classes rather than that it is impossible there. ALT remains useful on all networks (speed-ups of about ten on the measured
        Internet topologies), whereas the benefit of bidirectional search varies from 1.6 to more than 70."""),
        P("""*H3 (incremental repair)* is confirmed for the average case and refuted for the worst case, as discussed in
        Section {ref:sec:res-dynamic}."""),
        H3("Recommendations"),
        TAB("tab:recommend", "Recommended algorithms for typical situations in network systems",
            ["Situation", "Recommended technique", "Evidence"],
            [["Routing table of one router, small area (thousands of vertices)", "Dijkstra with a binary heap", "Figure {ref:fig:scaling}: at 4,096 vertices no queue is faster; a run takes a fraction of a millisecond"],
             ["Single-source computation on a large network with integer costs", "Dijkstra with a radix heap", "Tables {ref:tab:sssp}, {ref:tab:real-sssp}: within 10% of the best on roads, about 3 times faster than a binary heap on networks of small diameter"],
             ["Small range of link costs (hop count, few cost classes)", "Dial's bucket algorithm", "Figure {ref:fig:weights}: fastest for small $C$, unusable for large $C$"],
             ["Small-diameter network, no priority queue available or distributed execution", "SPFA with SLF / Bellman-Ford", "Tables {ref:tab:sssp}, {ref:tab:real-sssp}: competitive on GNM, BA and SKITTER, 3-200 times slower on deep networks"],
             ["Many path requests between distant points of a large, static, road-like network", "Contraction hierarchies", "Table {ref:tab:p2p}: hundreds to thousands of times faster than Dijkstra after seconds of preprocessing"],
             ["Path requests in a network without hierarchy", "ALT with 16-32 landmarks; bidirectional search where memory is short", "Tables {ref:tab:p2p}, {ref:tab:real-p2p}: about ten times faster on the measured Internet topologies after a few Dijkstra runs; contraction hierarchies impractical. Landmark bounds stay valid when costs increase, not when they decrease"],
             ["A link fails, recovers or changes its cost; large network or many trees", "Subtree repair with fall-back to recomputation", "Tables {ref:tab:subtree}, {ref:tab:dynamic}: two to five orders of magnitude on average; worst case equal to recomputation"]],
            size=9, widths=[5.4, 4.6, 6.5], left=True),
        P("""Two general observations follow. First, the structure of the network was at least as important as its size
        in these experiments: at a fixed size of one million vertices the cost per arc of the same program differs by a
        factor of three to four between a road network and a random graph, the ranking of the priority queues is
        reversed, label-correcting algorithms that are hopeless on road networks overtake Dijkstra's algorithm with a
        binary heap, and contraction hierarchies change from the best technique to an unusable one. A routing
        component should therefore be benchmarked on topologies that resemble its target network. Second, the measured
        times are not explained by operation counts: the cost per arc of the binary heap grows twelve-fold with the
        size of a random graph, and the sequentially accessed radix heap and buckets win where the bounds of
        Table {ref:tab:complexity} predict no such difference. The most plausible cause is the memory hierarchy, as
        reported by [@larkin2014], but cache misses were not measured here, so this remains an explanation and not a
        result. The same holds for the unexpectedly poor performance of the 4-ary and 8-ary heaps on road networks,
        which contradicts [@larkin2014] and may be a property of this implementation."""),
        H3("Limitations and threats to validity"),
        P("""(i) *Measurement.* All timings come from one laptop processor under a desktop operating system, pinned to
        one core whose sibling thread was not isolated; repeated runs of the same experiment differed by up to about
        30 per cent, and frequency scaling was not controlled. Medians, per-query minima and bootstrap intervals reduce
        but do not remove this noise, and differences of a few per cent between algorithms are not significant.
        Operation counts and all distances are deterministic. The timed region includes the initialisation of the
        queue, which differs between structures, and times of about a microsecond are close to the resolution of the
        clock. (ii) *Instances.* Most results rest on one instance per synthetic family and ten sources; the measured
        Internet topologies carry random, not engineered, link costs; all sizes are far beyond those of a single
        routing area. (iii) *Implementations.* The code is careful but not tuned to the level of the best published
        programs. The contraction hierarchy is several times slower to build than the state of the art, ALT is the
        plain unidirectional variant that evaluates all landmarks, and no external reference implementation was
        used for calibration. (iv) *Model.* ALT, contraction hierarchies and the dynamic tree assume symmetric link
        costs, whereas routing protocols allow different costs per direction; the dynamic tree keeps a single parent
        per vertex, i.e. no equal-cost multipath; only single-link events were studied; contraction-hierarchy queries
        return distances, not paths. (v) *Scope.* The repair algorithm was compared with recomputation only, not with
        the algorithms of Ramalingam and Reps or Narváez et al.; parallel algorithms and the algorithm of Duan et
        al. were not implemented; the share of the SPF computation in the total convergence time of a routing
        protocol [@francois2005] was not examined."""),
    ]


# ------------------------------------------------------------------------------------------ conclusion, abstract
def _key(S):
    T, Pp, DL, SB = S["sssp"], S["p2p"], S["dynamic_large"], S["subtree"]
    order = [g for g in DYN if g in DL]
    ch = [Pp[g]["algos"]["ch"]["speedup"] for g in ROAD8]
    alt = [Pp[g]["algos"]["alt"]["speedup"] for g in ROAD8]
    return dict(radix=T["GNM-1M"]["dijkstra_binary"]["ms"] / T["GNM-1M"]["dijkstra_radix"]["ms"],
                radix_real=(T["SKITTER"]["dijkstra_binary"]["ms"] / T["SKITTER"]["dijkstra_radix"]["ms"]) if "SKITTER" in T else None,
                ch=(min(ch), max(ch)), alt=(min(alt), max(alt)), dyn=(min(DL[g]["speedup"] for g in order), max(DL[g]["speedup"] for g in order)),
                dynb=(min(DL[g]["speedup_best_static"] for g in order), max(DL[g]["speedup_best_static"] for g in order)),
                exact=(min(SB[g]["mean_subtree"] for g in SB), max(SB[g]["mean_subtree"] for g in SB)),
                slf=(T["NY-d"]["spfa_slf"]["ms"] / T["NY-d"]["dijkstra_binary"]["ms"], T["FLA-d"]["spfa_slf"]["ms"] / T["FLA-d"]["dijkstra_binary"]["ms"]),
                rounds=T["FLA-d"]["bellman_ford"]["rounds"])


def conclusion(S):
    k = _key(S)
    return [
        H1s("Conclusion"),
        P("""The thesis set out to develop a unified implementation of shortest path algorithms and to analyse which of
        them should be used in which network system. The objectives stated in the introduction were met."""),
        P("""*Review.* The literature was reviewed from the classical algorithms of the 1950s to the results of
        2022-2026, including the first algorithm that beats Dijkstra's bound on sparse directed graphs, the proof of
        universal optimality of Dijkstra's algorithm, speed-up techniques for point-to-point queries, dynamic
        algorithms and the role of all of these in distance-vector, link-state and software-defined routing."""),
        P("""*Development.* A framework of about 1,800 lines of C++17 contains ten single-source algorithm variants, five
        point-to-point techniques including ALT and contraction hierarchies, and a dynamic shortest path tree, all on
        one graph representation and with common operation counters. For the subtree-repair scheme of incremental
        routing the thesis gives a complete proof of correctness for cost increases and decreases (Theorems 2.1 and
        2.2) and shows that the expected size of the repaired region after the failure of a random tree link equals
        the mean depth of the tree (Proposition 2.3). All implementations agree with each other on 24,960 randomised
        cross-checks, including networks with zero-weight links, and on every measurement reported."""),
        P("""*Experiments.* The algorithms were evaluated on four road networks of the 9th DIMACS Implementation Challenge,
        on grid, random, scale-free and geometric models with up to 4.2 million vertices, and on two measured
        topologies of the Internet with up to 1.7 million routers. The main findings are the following."""),
        OL(f"""No priority queue is best everywhere (H1 confirmed in part). On road networks, where the queue holds about
           a thousand vertices, no queue is measurably faster than the plain binary heap, and the choice of the queue
           matters far less than the choice of the algorithm. On networks of small diameter, where the queue holds
           more than half of the vertices, the radix heap is {k['radix']:.1f} times faster than the binary heap on the
           random model and {k['radix_real']:.1f} times on the measured Internet topology.""",
           f"""Label-correcting algorithms are competitive only on networks of small depth: SPFA with the SLF rule is
           faster than Dijkstra's algorithm with any comparison-based heap on the random, scale-free, geometric and
           measured Internet networks but {k['slf'][0]:.0f}-{k['slf'][1]:.0f} times slower on road networks, where
           Bellman-Ford needs on average {k['rounds']:,.0f} rounds on the Florida network.""",
           f"""Preprocessing pays off where the network has a hierarchy (H2 supported). On road networks contraction
           hierarchies answer random queries {sig(k['ch'][0])} to {sig(k['ch'][1])} times faster than Dijkstra's
           algorithm and ALT {k['alt'][0]:.0f}-{k['alt'][1]:.0f} times. On random, scale-free and measured Internet
           topologies the contraction hierarchy implemented here could not be built within its time limit; there ALT
           still gives a factor of about ten, whereas bidirectional search, very effective on the random model, gains
           less than a factor of three on the measured topologies.""",
           f"""After the failure of a tree link the expected number of labels to recompute is between
           {k['exact'][0]:.0f} and {k['exact'][1]:,.0f}, which is less than 0.2 per cent of every network studied. Over
           3,000 failures per network the mean repair was {sig(k['dyn'][0])} to {sig(k['dyn'][1])} times faster than
           recomputation with the same queue and {sig(k['dynb'][0])} to {sig(k['dynb'][1])} times faster than the
           fastest static algorithm; the worst case remains as expensive as a recomputation (H3 confirmed for the
           average case only)."""),
        P("""*Practical value.* The results were condensed into a decision table (Table {ref:tab:recommend}). The
        framework, the experiment plan and the raw data are public, so that the measurements can be repeated on other
        hardware and extended to other topologies."""),
        P("""*Limitations and further work.* The study is limited to sequential algorithms, one machine, symmetric link
        costs, single-link events and random link costs on the measured topologies; an internal review of a first
        version of this work also showed how unreliable a small sample is for the heavy-tailed repair cost, which is
        why that experiment was repeated on a twenty times larger sample and complemented by exact computation. The
        most valuable extensions are: engineered link costs and area-sized topologies; equal-cost multipath and
        batches of simultaneous failures; a comparison with the algorithms of Ramalingam and Reps and of Narváez et
        al.; customizable contraction hierarchies for changing costs; hardware-counter measurements to test the cache
        explanation; and an implementation of the algorithm of Duan et al. to find out at which size, if any, its
        asymptotic advantage becomes measurable."""),
    ]


def abstract_results(S):
    k = _key(S)
    return P(f"""Experiments on four road networks of the 9th DIMACS Implementation Challenge, on grid, random, scale-free
        and geometric models with up to 4.2 million vertices and on two measured Internet topologies show that the
        structure of the network decides which algorithm wins. On road networks no queue is measurably faster than a
        plain binary heap; on networks of small diameter, including a measured router-level map of the Internet, a
        radix heap is about three times faster and label-correcting algorithms overtake Dijkstra's algorithm with
        comparison-based heaps. Contraction hierarchies answer random queries on road networks {sig(k['ch'][0])} to
        {sig(k['ch'][1])} times faster than Dijkstra's algorithm, but could not be built in reasonable time on random,
        scale-free and Internet topologies. After the failure of a tree link the expected number of labels to
        recompute equals the mean depth of the tree, less than 0.2 per cent of every network studied, and the mean
        repair was {sig(k['dyn'][0])} to {sig(k['dyn'][1])} times faster than recomputation, while the worst case
        remains as expensive as a recomputation.""")


# ------------------------------------------------------------------------------------------ appendices
def appendices(S):
    Pp, D, T, CI = S["p2p"], S["dynamic"], S["sssp"], S.get("ci", {})
    nets = [g for g in MAIN + ["SKITTER"] if g in T]
    srows = []
    for a, label in SSSP_ROWS:
        srows.append([label] + [f"{ms(T[g][a]['min'])}\u2013{ms(T[g][a]['max'])}" if a in T[g] else "\u2013" for g in nets])
    arows = []
    for g in P2P_ORDER + ["CAIDA-AS", "SKITTER"]:
        if g not in Pp:
            continue
        for a, label in (("dijkstra", "Dijkstra"), ("bidirectional", "Bidirectional"), ("astar_euclid", "A" + AST + " (Euclidean)"), ("alt", "ALT-16"),
                         ("ch_nostall", "CH, no stalling"), ("ch", "CH")):
            if a in Pp[g]["algos"]:
                e = Pp[g]["algos"][a]
                c = CI.get("p2p", {}).get(g, {}).get(a)
                arows.append([short_grid(g), label, us(e["mean_us"]), us(e["median_us"]), f"{e['settled']:,.0f}", ratio(e["speedup"]),
                              f"{ratio(c[0])}\u2013{ratio(c[1])}" if c else "\u2013"])
    names = {"random_link/fail": "random link, failure", "tree_link/fail": "tree link, failure", "tree_cost/increase": "tree link, cost \u00d7 2"}
    drows = []
    for g in [x for x in MAIN if x in D]:
        for k, label in names.items():
            e = D[g][k]
            drows.append([short_grid(g), label, us(e["inc_mean_us"]), us(e["inc_median_us"]), ms(e["full_mean_us"] / 1000), ratio(e["speedup_of_means"]),
                          f"{e['aff_mean']:,.0f}", f"{e['aff_max']:,}"])
    return [
        ("appendix", dict(text="Structure of the software and reproduction of the results", label="app:software")),
        TAB("tab:files", "Files of the experimental framework", ["File", "Content"],
            [["src/graph.hpp", "CSR graph, DIMACS and edge-list readers, generators (grid, G(n, m), Barab\u00e1si-Albert, random geometric), largest component"],
             ["src/heaps.hpp", "Addressable d-ary heap, pairing heap, lazy binary heap, radix heap"],
             ["src/sssp.hpp", "Dijkstra (generic), Dial, Bellman-Ford, SPFA, SPFA with SLF"],
             ["src/p2p.hpp", "Early-termination Dijkstra, bidirectional Dijkstra, A" + AST + ", ALT, contraction hierarchies"],
             ["src/dynamic.hpp", "Dynamic shortest path tree (Algorithm 2.3 and the cost-decrease case)"],
             ["src/main.cpp", "Driver spbench: commands test, info, sssp, queue, subtree, p2p, dyn, dyn2"],
             ["experiments/run_all.py", "Complete experiment plan; writes results/raw/*.csv; stops if a run fails"],
             ["experiments/analyze.py", "Tables, figures, confidence intervals and summary.json from the raw records; consistency checks"],
             ["thesis/build.py", "Generates the thesis text with all numbers inserted from summary.json"],
             ["web/", "Interactive presentation of the work; its JavaScript port of the algorithms is cross-checked when the map data is built"]],
            size=9, widths=[4.2, 12.3], left=True),
        P("""To reproduce the results: unpack the data with `python experiments/unpack_data.py`; compile with
        `g++ -std=c++17 -O3 -march=native -o bin/spbench src/main.cpp`; run `bin/spbench test`, which must report zero
        failures; run `python experiments/run_all.py` (about three hours on the machine described in
        Section {ref:sec:methodology}) and `python experiments/analyze.py`. The road networks are the files USA-road-d
        and USA-road-t for NY, BAY, COL and FLA of the 9th DIMACS Implementation Challenge [@demetrescu2009]; the
        Internet topologies are as-Skitter and as-caida20071105 of the Stanford Large Network Dataset Collection
        (snap.stanford.edu/data); all other networks are generated by the program from fixed seeds."""),
        ("appendix", dict(text="Additional tables of results", label="app:tables")),
        TAB("tab:sssp-range", "Single-source shortest paths: minimum and maximum running time over the 10 sources, in milliseconds (medians in Tables {ref:tab:sssp} and {ref:tab:real-sssp})",
            ["Algorithm"] + [short_grid(g) for g in nets], srows, size=7, widths=[3.4] + [1.45] * len(nets)),
        TAB("tab:p2p-full", "Point-to-point queries: all techniques, with 95% bootstrap confidence intervals of the speed-up (ratio of mean times, 2,000 resamples of the query pairs)",
            ["Network", "Technique", "Mean, \u00b5s", "Median, \u00b5s", "Scanned vertices", "Speed-up", "95% interval"], arows, size=8,
            widths=[2.4, 3.2, 2.0, 2.0, 2.4, 1.8, 2.6]),
        TAB("tab:dynamic-small", "Dynamic shortest path tree, small sample: three event types, 150 events each, every repair verified. The mean values of this sample are unreliable because the cost distribution is heavy-tailed (Section 3.3)",
            ["Network", "Event", "Repair mean, \u00b5s", "Repair median, \u00b5s", "Recomp., ms", "Speed-up", "Discarded, mean", "Discarded, max"],
            drows, size=8, widths=[2.2, 3.4, 1.9, 2.0, 1.6, 1.5, 1.9, 1.9]),
        ("appendix", dict(text="Contribution of the authors", label="app:contribution")),
        TAB("tab:contrib", "Contribution matrix: share of each author in every part of the work, in per cent",
            ["Part of the work", "Kairzhan", "Abdurroshid", "Alim"],
            [["Literature review (Chapter 1)", "", "", ""],
             ["Single-source algorithms and priority queues (Sections 2.2, 3.1)", "", "", ""],
             ["Point-to-point techniques (Sections 2.3, 3.2)", "", "", ""],
             ["Dynamic shortest path tree and its proofs (Sections 2.4, 3.3)", "", "", ""],
             ["Experimental framework, verification, analysis", "", "", ""],
             ["Text of the thesis, presentation, site", "", "", ""]],
            widths=[9.3, 2.4, 2.4, 2.4]),
    ]
