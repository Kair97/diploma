"""Turns the raw measurements in results/raw/ into tables (CSV), a summary (JSON) and figures (PNG + PDF).

Usage (from the Diploma folder):   python experiments/analyze.py
"""
import csv
import json
import os
import statistics as st
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.environ.get("SP_RESULTS", os.path.join(ROOT, "results"))  # override to analyse another result set
RAW = os.path.join(RES, "raw")
TAB = os.path.join(RES, "tables")
FIG = os.path.join(RES, "figures")

# fixed categorical order (colour-blind-safe palette), always paired with a marker so that
# the figures remain readable in a black-and-white print
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "axes.axisbelow": True, "lines.linewidth": 1.8, "lines.markersize": 5, "legend.frameon": False,
    "figure.dpi": 100, "savefig.dpi": 200, "axes.titlesize": 9.5, "axes.titleweight": "bold",
})


def short(g):
    """Human-readable graph label from a spec such as 'dimacs:data/dimacs/USA-road-d.NY.gr'."""
    p = g.split(":")
    if p[0] == "dimacs":
        base = os.path.basename(p[1]).replace("USA-road-", "").replace(".gr", "")
        metric, region = base.split(".")
        return f"{region}-{metric}"
    if p[0] == "snap":
        return "SKITTER" if "skitter" in p[1] else "CAIDA-AS"
    if p[0] == "grid":
        return f"GRID-{p[1]}x{p[2]}" if len(p) > 2 else "GRID"
    if p[0] == "gnm":
        return f"GNM-{human(int(p[1]))}"
    if p[0] == "ba":
        return f"BA-{human(int(p[1]))}"
    if p[0] == "rgg":
        return f"RGG-{human(int(p[1]))}"
    return g


def human(n):
    if n >= 1 << 20 and n % (1 << 20) == 0:
        return f"{n >> 20}M"
    if n >= 1000000 and n % 1000000 == 0:
        return f"{n // 1000000}M"
    if n >= 1024 and n % 1024 == 0:
        return f"{n >> 10}k"
    return str(n)


def rows(name, tag):
    path = os.path.join(RAW, name + ".csv")
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [r for r in csv.reader(f) if r and r[0] == tag]


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".png"), bbox_inches="tight")
    fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight")
    plt.close(fig)


def write_table(name, header, body):
    with open(os.path.join(TAB, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(body)


ALGO_LABEL = {
    "dijkstra_binary": "Dijkstra, binary heap", "dijkstra_4ary": "Dijkstra, 4-ary heap", "dijkstra_8ary": "Dijkstra, 8-ary heap",
    "dijkstra_pairing": "Dijkstra, pairing heap", "dijkstra_lazy": "Dijkstra, lazy binary heap", "dijkstra_radix": "Dijkstra, radix heap",
    "dial": "Dial (buckets)", "spfa_slf": "SPFA + SLF", "spfa": "SPFA (FIFO)", "bellman_ford": "Bellman-Ford",
    "dijkstra": "Dijkstra", "bidirectional": "Bidirectional Dijkstra", "alt": "ALT", "ch": "CH", "ch_nostall": "CH, no stalling",
    "astar_euclid": "A* (Euclidean)",
}
SSSP_ORDER = ["dijkstra_binary", "dijkstra_4ary", "dijkstra_8ary", "dijkstra_pairing", "dijkstra_lazy", "dijkstra_radix", "dial",
              "spfa_slf", "spfa", "bellman_ford"]


def main():
    os.makedirs(TAB, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    S = {"checks": {}}

    # ------------------------------------------------------------ graphs
    info = {}
    body = []
    for r in rows("info", "I") + rows("info_p2p", "I") + rows("info_real", "I"):
        g = r[1]
        info[g] = dict(n=int(r[2]), m=int(r[3]), avgdeg=float(r[4]), maxdeg=int(r[5]), minw=int(r[6]), maxw=int(r[7]),
                       ecc=int(r[8]), hops=int(r[9]))
        body.append([short(g), r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9]])
    write_table("graphs", ["graph", "n", "arcs", "avg_degree", "max_degree", "min_w", "max_w", "weighted_ecc", "hop_ecc"], body)
    S["graphs"] = {short(g): v for g, v in info.items()}

    # ------------------------------------------------------------ SSSP main table
    t = defaultdict(lambda: defaultdict(list))
    extra = defaultdict(lambda: defaultdict(list))
    bad = 0
    for name in ("sssp_main", "sssp_slow", "sssp_real"):
        for r in rows(name, "S"):
            t[r[1]][r[4]].append(float(r[6]))
            extra[r[1]][r[4]].append((int(r[7]), int(r[8]), int(r[9])))
            bad += r[10] != "1"
    S["checks"]["sssp_mismatches"] = bad
    graphs = list(t)
    S["sssp"] = {}
    body = []
    for a in SSSP_ORDER:
        line = [ALGO_LABEL[a]]
        for g in graphs:
            if a in t[g]:
                med = st.median(t[g][a])
                S["sssp"].setdefault(short(g), {})[a] = dict(
                    ms=med, min=min(t[g][a]), max=max(t[g][a]), runs=len(t[g][a]),
                    scans=st.mean(x[0] for x in extra[g][a]), relaxed=st.mean(x[1] for x in extra[g][a]),
                    rounds=st.mean(x[2] for x in extra[g][a]))
                line.append(f"{med:.1f}")
            else:
                line.append("")
        body.append(line)
    write_table("sssp_main", ["algorithm"] + [short(g) for g in graphs], body)
    write_table("sssp_spread", ["graph", "algorithm", "runs", "min_ms", "median_ms", "max_ms"],
                [[short(g), ALGO_LABEL[a], len(t[g][a]), f"{min(t[g][a]):.2f}", f"{st.median(t[g][a]):.2f}", f"{max(t[g][a]):.2f}"]
                 for g in graphs for a in SSSP_ORDER if a in t[g]])
    seeds = defaultdict(lambda: defaultdict(dict))
    acc = defaultdict(list)
    for name in ("sssp_main", "sssp_seeds"):
        for r in rows(name, "S"):
            p = r[1].split(":")
            if p[0] in ("grid", "gnm", "ba", "rgg") and r[4] in ("dijkstra_binary", "dijkstra_radix", "dial", "spfa_slf"):
                acc[(p[0], p[-1], r[4])].append(float(r[6]))
    for (fam, seed, a), v in acc.items():
        seeds[fam][seed][a] = st.median(v)
    S["seeds"] = {fam: {seed: dict(d) for seed, d in sorted(fs.items())} for fam, fs in seeds.items()}
    write_table("sssp_seeds", ["family", "seed", "algorithm", "median_ms"],
                [[fam, seed, ALGO_LABEL[a], f"{v:.1f}"] for fam, fs in seeds.items() for seed, dd in sorted(fs.items()) for a, v in dd.items()])

    if graphs:
        # Figure: running time relative to the binary heap on four representative networks
        pick = [g for g in graphs if short(g) in ("FLA-d", "GRID-1000x1000", "GNM-1M", "BA-1M")]
        fig, axes = plt.subplots(1, len(pick), figsize=(10, 3.1), sharey=True)
        algs = [a for a in SSSP_ORDER if a not in ("bellman_ford", "spfa")]
        for ax, g in zip(axes, pick):
            base = st.median(t[g]["dijkstra_binary"])
            vals = [st.median(t[g][a]) / base for a in algs]
            y = range(len(algs))
            ax.barh(list(y), vals, height=0.62, color=COLORS[0])
            for yi, v in zip(y, vals):
                ax.text(v + 0.03, yi, f"{v:.2f}", va="center", fontsize=8, color=INK)
            ax.axvline(1, color=INK2, linewidth=0.8)
            ax.set_yticks(list(y))
            ax.set_yticklabels([ALGO_LABEL[a] for a in algs])
            ax.invert_yaxis()
            ax.set_title(short(g))
            ax.set_xlim(0, max(vals) * 1.25)
            ax.grid(axis="y", visible=False)
            ax.set_xlabel("time relative to binary heap")
        save(fig, "fig_sssp_relative")

    # ------------------------------------------------------------ queue statistics
    qs = defaultdict(lambda: dict(peak=[], dec=[]))
    for r in rows("queue", "F") + rows("queue_real", "F"):
        qs[r[1]]["peak"].append(int(r[5]))
        qs[r[1]]["dec"].append(int(r[6]))
        qs[r[1]]["n"], qs[r[1]]["m"] = int(r[2]), int(r[3])
    S["queue"] = {short(g): dict(peak_median=st.median(d["peak"]), peak_max=max(d["peak"]), peak_frac=st.median(d["peak"]) / d["n"],
                                 decrease_per_vertex=st.mean(d["dec"]) / d["n"]) for g, d in qs.items()}
    write_table("queue", ["graph", "n", "median_peak_queue", "max_peak_queue", "peak_percent_of_n", "decrease_keys_per_vertex"],
                [[short(g), d["n"], f"{st.median(d['peak']):.0f}", max(d["peak"]), f"{100 * st.median(d['peak']) / d['n']:.2f}",
                  f"{st.mean(d['dec']) / d['n']:.3f}"] for g, d in qs.items()])

    # ------------------------------------------------------------ scaling
    sc = defaultdict(lambda: defaultdict(dict))  # family -> algo -> n -> (ns per arc, ms)
    for name in ("sssp_scale", "sssp_scale_bf"):
        acc = defaultdict(list)
        for r in rows(name, "S"):
            acc[(r[1], r[4])].append(float(r[6]))
        for (g, a), v in acc.items():
            fam = g.split(":")[0]
            n, m = (lambda rr: (int(rr[2]), int(rr[3])))(next(r for r in rows(name, "S") if r[1] == g))
            sc[fam][a][n] = (st.median(v) * 1e6 / m, st.median(v), m)
    S["scale"] = {fam: {a: {str(n): dict(ns_per_arc=x[0], ms=x[1], m=x[2]) for n, x in sorted(d.items())} for a, d in fa.items()}
                  for fam, fa in sc.items()}
    if sc:
        fams = [("gnm", "Random graphs G(n, m), m = 4n"), ("grid", "Grids"), ("rgg", "Random geometric graphs")]
        algs = ["dijkstra_binary", "dijkstra_lazy", "dijkstra_radix", "dial", "spfa_slf", "bellman_ford"]
        fig, axes = plt.subplots(1, 3, figsize=(10, 3.2))
        for ax, (fam, title) in zip(axes, fams):
            for i, a in enumerate(algs):
                d = sc[fam].get(a, {})
                if not d:
                    continue
                xs = sorted(d)
                ax.plot(xs, [d[x][0] for x in xs], color=COLORS[i], marker=MARKERS[i], label=ALGO_LABEL[a])
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_title(title)
            ax.set_xlabel("number of vertices n")
        axes[0].set_ylabel("time per arc, ns")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=6, bbox_to_anchor=(0.5, -0.03), fontsize=8)
        save(fig, "fig_sssp_scaling")
        body = []
        for fam, _ in fams:
            for a in algs:
                d = sc[fam].get(a, {})
                for n in sorted(d):
                    body.append([fam, ALGO_LABEL[a], n, d[n][2], f"{d[n][1]:.3f}", f"{d[n][0]:.2f}"])
        write_table("sssp_scaling", ["family", "algorithm", "n", "arcs", "median_ms", "ns_per_arc"], body)

    # ------------------------------------------------------------ weight range
    wr = defaultdict(lambda: defaultdict(dict))
    acc = defaultdict(list)
    for r in rows("sssp_weights", "S"):
        acc[(r[1], r[4])].append(float(r[6]))
    for (g, a), v in acc.items():
        p = g.split(":")
        wr[p[0]][a][int(p[3])] = st.median(v)
    S["weights"] = {fam: {a: {str(c): v for c, v in sorted(d.items())} for a, d in fa.items()} for fam, fa in wr.items()}
    if wr:
        fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.0))
        algs = ["dijkstra_binary", "dijkstra_lazy", "dijkstra_radix", "dial"]
        for ax, (fam, title) in zip(axes, [("gnm", "Random graph, n = 2^20, m = 4n"), ("grid", "Grid 1024 x 1024")]):
            for i, a in enumerate(algs):
                d = wr[fam].get(a, {})
                xs = sorted(d)
                ax.plot(xs, [d[x] for x in xs], color=COLORS[i], marker=MARKERS[i], label=ALGO_LABEL[a])
            ax.set_xscale("log", base=2)
            ax.set_title(title)
            ax.set_xlabel("maximum arc weight C")
            ax.set_ylim(bottom=0)
        axes[0].set_ylabel("median time, ms")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.03), fontsize=8)
        save(fig, "fig_sssp_weights")
        body = [[fam, ALGO_LABEL[a], c, f"{v:.1f}"] for fam in wr for a in algs for c, v in sorted(wr[fam].get(a, {}).items())]
        write_table("sssp_weights", ["family", "algorithm", "C", "median_ms"], body)

    # ------------------------------------------------------------ point-to-point, random pairs
    def load_p2p(name):
        qq = defaultdict(lambda: defaultdict(lambda: dict(us=[], settled=[])))
        pp = defaultdict(dict)
        nbad = 0
        for r in rows(name, "Q"):
            if len(r) < 11:  # truncated last line of an interrupted run
                continue
            qq[r[1]][r[2]]["us"].append(float(r[7]))
            qq[r[1]][r[2]]["settled"].append(int(r[8]))
            nbad += r[10] != "1"
        for r in rows(name, "P"):
            pp[r[1]][r[2]] = dict(seconds=float(r[3]), bytes=int(r[4]), extra=int(r[5]))
        return qq, pp, nbad

    q, prep, bad = load_p2p("p2p_random")
    q2, prep2, bad2 = load_p2p("p2p_random_b")
    q3, prep3, bad3 = load_p2p("p2p_real")
    for g in q3:
        q[g], prep[g] = q3[g], prep3[g]
    bad += bad2 + bad3
    repetitions = {}
    for g in q:
        repetitions[g] = 1
        if g in q2:
            repetitions[g] = 2
            for a in q[g]:
                if a in q2[g] and len(q2[g][a]["us"]) == len(q[g][a]["us"]):
                    q[g][a]["us"] = [min(x, y) for x, y in zip(q[g][a]["us"], q2[g][a]["us"])]
            for a in prep[g]:
                if a in prep2[g]:
                    prep[g][a]["seconds"] = min(prep[g][a]["seconds"], prep2[g][a]["seconds"])
    S["checks"]["p2p_random_mismatches"] = bad
    S["p2p"] = {}
    body = []
    P2P_ORDER = ["dijkstra", "bidirectional", "astar_euclid", "alt", "ch_nostall", "ch"]
    for g in q:
        base = st.mean(q[g]["dijkstra"]["us"])
        S["p2p"][short(g)] = {"prep": prep[g], "n": info.get(g, {}).get("n"), "m": info.get(g, {}).get("m"), "algos": {},
                              "repetitions": repetitions[g]}
        for a in P2P_ORDER:
            if a not in q[g]:
                continue
            us, se = q[g][a]["us"], q[g][a]["settled"]
            d = dict(mean_us=st.mean(us), median_us=st.median(us), settled=st.mean(se), speedup=base / st.mean(us), queries=len(us))
            S["p2p"][short(g)]["algos"][a] = d
            body.append([short(g), ALGO_LABEL[a], f"{d['mean_us']:.1f}", f"{d['median_us']:.1f}", f"{d['settled']:.0f}", f"{d['speedup']:.1f}"])
    write_table("p2p_random", ["graph", "algorithm", "mean_us", "median_us", "mean_settled", "speedup_vs_dijkstra"], body)
    body = []
    for g in prep:
        for a, d in prep[g].items():
            body.append([short(g), a, f"{d['seconds']:.2f}", d["bytes"], d["extra"]])
    write_table("p2p_preprocessing", ["graph", "technique", "seconds", "bytes_or_contracted", "shortcuts"], body)
    if q:
        fig, ax = plt.subplots(figsize=(8.2, 3.6))
        gl = list(q)
        series = ["bidirectional", "alt", "ch"]
        for i, a in enumerate(series):
            xs, ys = [], []
            for k, g in enumerate(gl):
                if a in q[g]:
                    xs.append(k)
                    ys.append(st.mean(q[g]["dijkstra"]["us"]) / st.mean(q[g][a]["us"]))
            ax.scatter(xs, ys, s=46, color=COLORS[i], marker=MARKERS[i], label=ALGO_LABEL[a], zorder=3, edgecolor="white", linewidth=0.8)
        ax.axhline(1, color=INK2, linewidth=0.8)
        ax.set_yscale("log")
        ax.set_xticks(range(len(gl)))
        ax.set_xticklabels([short(g) for g in gl], rotation=35, ha="right")
        ax.set_ylabel("speed-up over Dijkstra (mean query time)")
        ax.legend(loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.12))
        save(fig, "fig_p2p_speedup")

    # ------------------------------------------------------------ Dijkstra rank
    rk = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    bad = 0
    for r in rows("p2p_rank", "Q"):
        rk[r[1]][r[2]][int(r[3])].append(float(r[7]))
        bad += r[10] != "1"
    S["checks"]["p2p_rank_mismatches"] = bad
    S["rank"] = {short(g): {a: {str(k): st.median(v) for k, v in sorted(d.items())} for a, d in ga.items()} for g, ga in rk.items()}
    if rk:
        gl = list(rk)
        fig, axes = plt.subplots(1, len(gl), figsize=(3.5 * len(gl), 3.2), sharey=True)
        series = ["dijkstra", "bidirectional", "alt", "ch"]
        for ax, g in zip(axes, gl):
            for i, a in enumerate(series):
                d = rk[g][a]
                xs = sorted(d)
                ax.plot(xs, [st.median(d[x]) for x in xs], color=COLORS[i], marker=MARKERS[i], label=ALGO_LABEL[a])
            ax.set_yscale("log")
            ax.set_title(short(g))
            ax.set_xlabel("Dijkstra rank of the target, log2")
            ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(2))
        axes[0].set_ylabel("median query time, microseconds")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.03), fontsize=8)
        save(fig, "fig_p2p_rank")

    # ------------------------------------------------------------ number of landmarks
    lm = defaultdict(lambda: defaultdict(lambda: dict(us=[], settled=[], dus=[], dsettled=[])))
    lmprep = defaultdict(dict)
    path = os.path.join(RAW, "alt_landmarks.csv")
    if os.path.exists(path):
        cur = None
        with open(path) as f:
            for r in csv.reader(f):
                if r[0] == "P" and r[2].startswith("alt"):
                    cur = int(r[2][3:])
                    lmprep[r[1]][cur] = dict(seconds=float(r[3]), bytes=int(r[4]))
                elif r[0] == "Q" and r[2] == "alt":
                    lm[r[1]][cur]["us"].append(float(r[7]))
                    lm[r[1]][cur]["settled"].append(int(r[8]))
                elif r[0] == "Q" and r[2] == "dijkstra":
                    lm[r[1]][cur]["dus"].append(float(r[7]))
                    lm[r[1]][cur]["dsettled"].append(int(r[8]))
    S["landmarks"] = {}
    body = []
    for g in lm:
        S["landmarks"][short(g)] = {}
        for k in sorted(lm[g]):
            e = lm[g][k]
            d = dict(mean_us=st.mean(e["us"]), settled=st.mean(e["settled"]), dijkstra_us=st.mean(e["dus"]),
                     dijkstra_settled=st.mean(e["dsettled"]), speedup=st.mean(e["dus"]) / st.mean(e["us"]),
                     reduction=st.mean(e["dsettled"]) / st.mean(e["settled"]), **lmprep[g].get(k, {}))
            S["landmarks"][short(g)][str(k)] = d
            body.append([short(g), k, f"{d['mean_us']:.1f}", f"{d['settled']:.0f}", f"{d['reduction']:.1f}", f"{d['speedup']:.1f}",
                         f"{d.get('seconds', 0):.2f}", d.get("bytes", 0)])
    write_table("alt_landmarks", ["graph", "landmarks", "mean_us", "mean_settled", "search_space_reduction", "speedup_vs_dijkstra_same_run",
                                  "prep_seconds", "bytes"], body)
    if lm:
        fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.0))
        for i, g in enumerate(lm):
            ks = sorted(lm[g])
            d = S["landmarks"][short(g)]
            axes[0].plot(ks, [d[str(k)]["reduction"] for k in ks], color=COLORS[i], marker=MARKERS[i], label=short(g))
            axes[1].plot(ks, [d[str(k)]["speedup"] for k in ks], color=COLORS[i], marker=MARKERS[i], label=short(g))
        for ax, title in zip(axes, ["Reduction of the search space", "Speed-up in query time"]):
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.set_xlabel("number of landmarks k")
            ax.set_title(title)
        axes[0].set_ylabel("factor relative to Dijkstra")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.03), fontsize=8)
        save(fig, "fig_alt_landmarks")

    # ------------------------------------------------------------ dynamic SPT
    dy = defaultdict(lambda: defaultdict(lambda: dict(inc=[], full=[], aff=[])))
    bad = 0
    for r in rows("dynamic", "D") + rows("dynamic_real", "D"):
        d = dy[r[1]][r[3] + "/" + r[4]]
        d["inc"].append(float(r[5]))
        d["full"].append(float(r[6]))
        d["aff"].append(int(r[7]))
        bad += r[8] != "1"
    S["checks"]["dynamic_mismatches"] = bad
    S["dynamic"] = {}
    body = []
    for g in dy:
        n = info[g]["n"]
        S["dynamic"][short(g)] = {}
        for kind, d in dy[g].items():
            e = dict(events=len(d["inc"]), inc_mean_us=st.mean(d["inc"]), inc_median_us=st.median(d["inc"]), inc_max_us=max(d["inc"]),
                     full_mean_us=st.mean(d["full"]), full_median_us=st.median(d["full"]),
                     speedup_of_means=st.mean(d["full"]) / st.mean(d["inc"]),
                     aff_mean=st.mean(d["aff"]), aff_median=st.median(d["aff"]), aff_max=max(d["aff"]),
                     aff_mean_frac=st.mean(d["aff"]) / n, aff_max_frac=max(d["aff"]) / n,
                     share_untouched=sum(1 for a in d["aff"] if a == 0) / len(d["aff"]),
                     share_slower=sum(1 for i, f in zip(d["inc"], d["full"]) if i > f) / len(d["inc"]))
            S["dynamic"][short(g)][kind] = e
            body.append([short(g), kind, e["events"], f"{e['inc_mean_us']:.1f}", f"{e['inc_median_us']:.1f}", f"{e['inc_max_us']:.0f}",
                         f"{e['full_mean_us']:.0f}", f"{e['speedup_of_means']:.1f}", f"{e['aff_mean']:.0f}", f"{e['aff_median']:.0f}",
                         e["aff_max"], f"{100 * e['aff_mean_frac']:.3f}", f"{100 * e['share_slower']:.1f}"])
    write_table("dynamic", ["graph", "event", "events", "inc_mean_us", "inc_median_us", "inc_max_us", "full_mean_us", "speedup_of_means",
                            "affected_mean", "affected_median", "affected_max", "affected_mean_percent", "percent_events_slower_than_full"], body)
    if dy:
        fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3))
        for i, g in enumerate(dy):
            n = info[g]["n"]
            a = sorted(max(x, 1) / n for x in dy[g]["tree_link/fail"]["aff"])
            ys = [(k + 1) / len(a) for k in range(len(a))]
            axes[0].step(a, ys, where="post", color=COLORS[i % 8], label=short(g), linewidth=1.5)
            d = dy[g]["tree_link/fail"]
            sp = sorted(f / max(x, 1e-3) for x, f in zip(d["inc"], d["full"]))
            axes[1].step(sp, [(k + 1) / len(sp) for k in range(len(sp))], where="post", color=COLORS[i % 8], label=short(g), linewidth=1.5)
        axes[0].set_xscale("log")
        axes[0].set_xlabel("affected vertices / n")
        axes[0].set_ylabel("share of tree-link failures")
        axes[0].set_title("Size of the repaired region")
        axes[1].set_xscale("log")
        axes[1].axvline(1, color=INK2, linewidth=0.8)
        axes[1].set_xlabel("time of full Dijkstra / time of repair")
        axes[1].set_title("Speed-up of the incremental repair")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=8, bbox_to_anchor=(0.5, -0.03), fontsize=7.5, handlelength=1.4, columnspacing=1.0)
        save(fig, "fig_dynamic_small_sample")

    # ------------------------------------------------------------ dynamic SPT, large sample (3 roots x 1000 tree-link failures)
    dl = defaultdict(lambda: dict(full=[], aff=[], fail=[], rec=[], checked=0, bad=0))
    # The experiment is run twice with the same seeds, so both files contain the same events in the same order;
    # each time is the minimum over the repetitions, which removes interference from other processes.
    rep_b = {tag: rows("dynamic_large_b", tag) for tag in "BE"}
    for tag in "BE":
        first = rows("dynamic_large", tag)
        if rep_b[tag] and (len(rep_b[tag]) != len(first) or any(x[1:4] != y[1:4] for x, y in zip(first, rep_b[tag]) if tag == "E")):
            raise SystemExit("dynamic_large repetitions do not contain the same events")
    S["dynamic_large_repetitions"] = 2 if rep_b["E"] else 1
    for i, r in enumerate(rows("dynamic_large", "B")):
        other = float(rep_b["B"][i][3]) if rep_b["B"] else float("inf")
        dl[r[1]]["full"].append(min(float(r[3]), other))
    for i, r in enumerate(rows("dynamic_large", "E")):
        o = rep_b["E"][i] if rep_b["E"] else None
        e = dl[r[1]]
        e["aff"].append(int(r[3]))
        e["fail"].append(min(float(r[4]), float(o[4])) if o else float(r[4]))
        e["rec"].append(min(float(r[6]), float(o[6])) if o else float(r[6]))
        e["checked"] += int(r[7]) + (int(o[7]) if o else 0)
        e["bad"] += (int(r[7]) and r[8] != "1") + (int(o[7]) and o[8] != "1" if o else 0)
    S["dynamic_large"] = {}
    S["checks"]["dynamic_large_mismatches"] = sum(e["bad"] for e in dl.values())
    body = []
    import numpy as _np
    _rng = _np.random.default_rng(2026)
    for g, e in dl.items():
        n = info[g]["n"]
        full = st.median(e["full"])
        fail = _np.asarray(e["fail"])
        boot = fail[_rng.integers(0, len(fail), size=(2000, len(fail)))].mean(axis=1)
        best_static = min((v["ms"] for v in S["sssp"].get(short(g), {}).values()), default=None)
        o = dict(events=len(fail), verified=e["checked"], full_median_us=full, fail_mean_us=float(fail.mean()), fail_median_us=float(_np.median(fail)),
                 fail_p99_us=float(_np.percentile(fail, 99)), fail_max_us=float(fail.max()), rec_mean_us=st.mean(e["rec"]),
                 aff_mean=st.mean(e["aff"]), aff_median=st.median(e["aff"]), aff_max=max(e["aff"]), aff_max_frac=max(e["aff"]) / n,
                 speedup=full / float(fail.mean()), speedup_ci=[full / float(_np.percentile(boot, 97.5)), full / float(_np.percentile(boot, 2.5))],
                 speedup_median=full / float(_np.median(fail)), share_slower=float((fail > full).mean()),
                 best_static_ms=best_static, speedup_best_static=(best_static * 1000 / float(fail.mean())) if best_static else None,
                 us_per_affected=float(fail.sum() / max(1, sum(e["aff"]))), us_per_vertex_full=full / n)
        S["dynamic_large"][short(g)] = o
        body.append([short(g), o["events"], f"{full / 1000:.1f}", f"{o['fail_mean_us']:.1f}", f"{o['fail_median_us']:.1f}", f"{o['fail_p99_us']:.0f}",
                     f"{o['fail_max_us']:.0f}", f"{o['aff_mean']:.1f}", o["aff_max"], f"{o['speedup']:.0f}", f"{o['speedup_ci'][0]:.0f}",
                     f"{o['speedup_ci'][1]:.0f}", f"{o['speedup_best_static']:.0f}" if best_static else "", f"{100 * o['share_slower']:.2f}"])
    write_table("dynamic_large", ["graph", "events", "full_median_ms", "repair_mean_us", "repair_median_us", "repair_p99_us", "repair_max_us",
                                  "affected_mean", "affected_max", "speedup (full median / repair mean)", "ci95_low", "ci95_high",
                                  "speedup vs fastest static algorithm", "percent of repairs slower than full"], body)
    if dl:
        fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3))
        for i, (g, e) in enumerate(dl.items()):
            n = info[g]["n"]
            a = sorted(max(x, 1) / n for x in e["aff"])
            ys = [(k + 1) / len(a) for k in range(len(a))]
            ls = "-" if i < 8 else "--"
            axes[0].step(a, ys, where="post", color=COLORS[i % 8], label=short(g), linewidth=1.5, linestyle=ls)
            full = st.median(e["full"])
            sp = sorted(full / max(x, 0.05) for x in e["fail"])
            axes[1].step(sp, [(k + 1) / len(sp) for k in range(len(sp))], where="post", color=COLORS[i % 8], label=short(g), linewidth=1.5, linestyle=ls)
        axes[0].set_xscale("log")
        axes[0].set_xlabel("affected vertices / n")
        axes[0].set_ylabel("share of tree-link failures")
        axes[0].set_title("Size of the repaired region")
        axes[1].set_xscale("log")
        axes[1].axvline(1, color=INK2, linewidth=0.8)
        axes[1].set_xlabel("time of full Dijkstra / time of repair")
        axes[1].set_title("Speed-up of the incremental repair")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="upper center", ncol=5, bbox_to_anchor=(0.5, -0.03), fontsize=7.5, handlelength=1.6, columnspacing=1.0)
        save(fig, "fig_dynamic")

    # ------------------------------------------------------------ exact size of the region affected by a tree-link failure
    sub = defaultdict(list)
    for r in rows("subtree", "T"):
        sub[r[1]].append([float(x) for x in r[3:]])
    S["subtree"] = {}
    body = []
    for g, rs in sub.items():
        n = info[g]["n"]
        cols = list(zip(*rs))
        e = dict(roots=len(rs), mean_depth=st.mean(cols[1]), mean_subtree=st.mean(cols[2]), identity_gap=max(abs(a - b) for a, b in zip(cols[1], cols[2])),
                 p50=st.median(cols[3]), p90=st.median(cols[4]), p99=st.median(cols[5]), p999=st.median(cols[6]), max=max(cols[7]),
                 mean_frac=st.mean(cols[2]) / n, min_mean=min(cols[2]), max_mean=max(cols[2]))
        S["subtree"][short(g)] = e
        body.append([short(g), n, f"{e['mean_subtree']:.1f}", f"{e['min_mean']:.1f}", f"{e['max_mean']:.1f}", f"{e['p50']:.0f}", f"{e['p90']:.0f}",
                     f"{e['p99']:.0f}", f"{e['p999']:.0f}", f"{e['max']:.0f}", f"{100 * e['mean_frac']:.4f}"])
    write_table("subtree", ["graph", "n", "mean_affected (= mean hop depth)", "min over roots", "max over roots", "median", "p90", "p99", "p99.9",
                            "max", "mean_percent_of_n"], body)
    S["checks"]["subtree_identity_max_gap"] = max([e["identity_gap"] for e in S["subtree"].values()] or [0])

    # ------------------------------------------------------------ bootstrap confidence intervals (95%, 2000 resamples, paired)
    import numpy as np
    rng = np.random.default_rng(12345)

    def ratio_ci(num, den):
        num, den = np.asarray(num, float), np.asarray(den, float)
        idx = rng.integers(0, len(num), size=(2000, len(num)))
        r = num[idx].mean(axis=1) / den[idx].mean(axis=1)
        return [float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))]

    S["ci"] = {"p2p": {}, "dynamic": {}}
    body = []
    for g in q:
        S["ci"]["p2p"][short(g)] = {}
        for a in ("bidirectional", "alt", "ch"):
            if a in q[g]:
                ci = ratio_ci(q[g]["dijkstra"]["us"], q[g][a]["us"])
                S["ci"]["p2p"][short(g)][a] = ci
                body.append(["p2p", short(g), a, f"{S['p2p'][short(g)]['algos'][a]['speedup']:.2f}", f"{ci[0]:.2f}", f"{ci[1]:.2f}"])
    for g in dy:
        S["ci"]["dynamic"][short(g)] = {}
        for kind, d in dy[g].items():
            ci = ratio_ci(d["full"], d["inc"])
            S["ci"]["dynamic"][short(g)][kind] = ci
            body.append(["dynamic", short(g), kind, f"{S['dynamic'][short(g)][kind]['speedup_of_means']:.1f}", f"{ci[0]:.1f}", f"{ci[1]:.1f}"])
    write_table("confidence_intervals", ["experiment", "graph", "technique_or_event", "speedup", "ci95_low", "ci95_high"], body)

    with open(os.path.join(RES, "summary.json"), "w") as f:
        json.dump(S, f, indent=1)
    print("checks:", S["checks"])
    print("figures:", sorted(os.listdir(FIG)))


if __name__ == "__main__":
    main()
