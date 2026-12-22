"""Runs every experiment reported in the thesis and stores the raw measurements in results/raw/.

Usage (from the Diploma folder):   python experiments/run_all.py [experiment-name ...]
A finished experiment is skipped when its output file already exists (delete the file to repeat it).
Experiments are run strictly one after another so that timings do not disturb each other.
"""
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin", "spbench.exe")
RAW = os.path.join(ROOT, "results", "raw")
# On processors with performance and efficiency cores the scheduler may move a background process to a slow
# core, which changes timings by a factor of two. Every run is therefore pinned to one core (logical CPU 2,
# a performance core on the test machine) and started with high priority. Set PIN = [] on other systems.
PIN = ["cmd", "/c", "start", "/wait", "/b", "/high", "/affinity", "4"] if os.name == "nt" else []
D = "data/dimacs/"

ROAD_D = [f"dimacs,{D}USA-road-d.{r}.gr" for r in ("NY", "BAY", "COL", "FLA")]
ROAD_T = [f"dimacs,{D}USA-road-t.{r}.gr" for r in ("NY", "BAY", "COL", "FLA")]
REAL = ["snap,data/snap/as-skitter.txt,1000,1", "snap,data/snap/as-caida20071105.txt,1000,1"]
SYN_1M = ["grid,1000,1000,1000,1", "gnm,1000000,4000000,1000,1", "ba,1000000,4,1000,1", "rgg,1000000,8,1"]

FAST = "dijkstra_binary+dijkstra_4ary+dijkstra_8ary+dijkstra_pairing+dijkstra_lazy+dijkstra_radix+dial+spfa_slf"
SLOW = "spfa+bellman_ford"
SCALE = "dijkstra_binary+dijkstra_4ary+dijkstra_pairing+dijkstra_lazy+dijkstra_radix+dial+spfa_slf"
WEIGHT = "dijkstra_binary+dijkstra_lazy+dijkstra_radix+dial"


def scale_graphs(max_exp=22):
    out = []
    for e in range(12, max_exp + 1, 2):
        n = 1 << e
        side = 1 << (e // 2)
        out += [f"gnm,{n},{4 * n},1000,1", f"grid,{side},{side},1000,1", f"rgg,{n},8,1"]
    return out


EXPERIMENTS = {
    # name: list of argument lists
    "info": [["info", g] for g in ROAD_D + ROAD_T + SYN_1M],
    "info_p2p": [["info", g] for g in ("grid,512,512,1000,1", "rgg,262144,8,1", "ba,16384,4,1000,1", "gnm,16384,65536,1000,1",
                                       "ba,262144,4,1000,1", "gnm,262144,1048576,1000,1")],
    "sssp_main": [["sssp", g, "10", "1", FAST] for g in ROAD_D + SYN_1M],
    "sssp_slow": [["sssp", g, "10", "1", SLOW] for g in ROAD_D + SYN_1M],   # results/raw/sssp_slow.csv from 8 Dec has 3 sources: delete it to re-measure
    # the same four synthetic families generated with two further seeds (variation between instances)
    "sssp_seeds": [["sssp", g.rsplit(",", 1)[0] + "," + str(seed), "5", "1", "dijkstra_binary+dijkstra_radix+dial+spfa_slf"]
                   for g in SYN_1M for seed in (2, 3)],
    "sssp_scale": [["sssp", g, "5", "1", SCALE] for g in scale_graphs()],
    "sssp_scale_bf": [["sssp", g, "3", "1", "bellman_ford"] for g in scale_graphs(18)],
    "sssp_weights": [["sssp", f"gnm,1048576,4194304,{c},1", "5", "1", WEIGHT] for c in (1, 16, 256, 4096, 65536, 1048576)]
    + [["sssp", f"grid,1024,1024,{c},1", "5", "1", WEIGHT] for c in (1, 16, 256, 4096, 65536, 1048576)],
    "p2p_random": [["p2p", g, "1000", "1", "16", "random", "900"] for g in ROAD_D + ROAD_T + ["grid,512,512,1000,1", "rgg,262144,8,1"]]
    + [["p2p", g, "1000", "1", "16", "random", "300"] for g in ("ba,16384,4,1000,1", "gnm,16384,65536,1000,1")]
    + [["p2p", g, "1000", "1", "16", "random", "120"] for g in ("ba,262144,4,1000,1", "gnm,262144,1048576,1000,1")],
    # repetition of the queries on the networks whose preprocessing finishes; analyze.py uses, per network,
    # the repetition with the smaller mean time of Dijkstra's algorithm (the one less disturbed by other processes)
    "p2p_random_b": [["p2p", g, "1000", "1", "16", "random", "900"] for g in ROAD_D + ROAD_T + ["grid,512,512,1000,1", "rgg,262144,8,1"]],
    "p2p_rank": [["p2p", g, "100", "1", "16", "rank", "900"] for g in (ROAD_D[0], ROAD_D[3], ROAD_T[3])],
    "alt_landmarks": [["p2p", g, "200", "1", str(k), "random", "0.01"] for g in (ROAD_D[0], ROAD_D[3], "rgg,262144,8,1", "ba,262144,4,1000,1")
                      for k in (1, 2, 4, 8, 16, 32, 64)],
    # measured Internet topologies (SNAP): as-Skitter (router-level traceroute graph) and CAIDA AS relationships
    "info_real": [["info", g] for g in REAL],
    "sssp_real": [["sssp", REAL[0], "10", "1", FAST], ["sssp", REAL[0], "10", "1", SLOW]],
    "queue_real": [["queue", REAL[0], "10", "1"]],
    "p2p_real": [["p2p", REAL[1], "1000", "1", "16", "random", "300"], ["p2p", REAL[0], "200", "1", "16", "random", "60"]],
    "dynamic_real": [["dyn", REAL[0], "3", "30", "1"]],
    # exact size distribution of the region affected by a tree-link failure (all tree edges, 10 roots)
    "subtree": [["subtree", g, "10", "1"] for g in ROAD_D + SYN_1M + REAL],
    "queue": [["queue", g, "10", "1"] for g in ROAD_D + SYN_1M],
    "dynamic_large": [["dyn2", g, "3", "1000", "1"] for g in ROAD_D + SYN_1M + [REAL[0]]],
    # second repetition with the same seeds; analyze.py takes the minimum per event
    "dynamic_large_b": [["dyn2", g, "3", "1000", "1"] for g in ROAD_D + SYN_1M + [REAL[0]]],
    "dynamic": [["dyn", g, "3", "50", "1"] for g in ROAD_D + SYN_1M],
}


def main():
    os.makedirs(RAW, exist_ok=True)
    names = sys.argv[1:] or list(EXPERIMENTS)
    for name in names:
        out_path = os.path.join(RAW, name + ".csv")
        if os.path.exists(out_path):
            print(f"[skip] {name}")
            continue
        t0 = time.time()
        tmp = out_path + ".part"
        with open(tmp, "w") as out:
            for args in EXPERIMENTS[name]:
                print(f"[{name}] {' '.join(args)}", flush=True)
                r = subprocess.run(PIN + [BIN] + args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                if r.returncode != 0:  # never continue with an incomplete result file
                    raise SystemExit(f"FAILED: {' '.join(args)}\n{r.stderr.strip()}")
                out.write(r.stdout)
                out.flush()
        os.replace(tmp, out_path)
        print(f"[done] {name} in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
