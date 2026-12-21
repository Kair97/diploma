"""Draws the architecture diagram of the framework (Figure 2.1) into results/figures/."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, "results", "figures")
INK, INK2, EDGE, FILL, FILL2 = "#191919", "#666666", "#257de0", "#eaf2fc", "#f4f4f4"


def box(ax, x, y, w, h, title, lines, fill=FILL, edge=EDGE):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", linewidth=1.1, edgecolor=edge, facecolor=fill))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top", fontsize=9, fontweight="bold", color=INK)
    ax.text(x + w / 2, y + h - 0.52, "\n".join(lines), ha="center", va="top", fontsize=7.6, color=INK2, linespacing=1.35)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=INK2, linewidth=1.0, shrinkA=0, shrinkB=0))


def main():
    os.makedirs(FIG, exist_ok=True)
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    # layer 1: inputs
    box(ax, 0.1, 4.2, 2.5, 1.6, "Inputs", ["DIMACS road networks (.gr)", "edge lists", "generators: grid, G(n,m),", "scale-free, geometric"], FILL2, INK2)
    # layer 2: library
    box(ax, 3.2, 4.2, 2.5, 1.6, "graph.hpp", ["CSR graph", "loaders and generators", "largest component"])
    box(ax, 6.3, 4.2, 2.5, 1.6, "heaps.hpp", ["d-ary, pairing,", "lazy binary, radix", "common interface"])
    box(ax, 0.1, 2.0, 2.7, 1.7, "sssp.hpp", ["Dijkstra<Queue>, Dial,", "Bellman-Ford,", "SPFA, SPFA + SLF"])
    box(ax, 3.2, 2.0, 2.7, 1.7, "p2p.hpp", ["early-stop Dijkstra,", "bidirectional, A*,", "ALT, contraction hierarchies"])
    box(ax, 6.3, 2.0, 2.5, 1.7, "dynamic.hpp", ["dynamic shortest", "path tree: link failure,", "recovery, cost change"])
    # layer 3: driver and scripts
    box(ax, 9.4, 3.1, 2.5, 2.7, "spbench (main.cpp)", ["test   cross-validation", "info   network statistics", "sssp   single-source runs", "p2p    queries, ranks", "dyn    update events", "output: CSV records"], FILL2, INK2)
    box(ax, 9.4, 0.2, 2.5, 2.3, "Python scripts", ["run_all.py: experiment plan", "analyze.py: medians,", "tables, figures,", "consistency checks"], FILL2, INK2)
    box(ax, 3.2, 0.2, 5.6, 1.2, "Results", ["raw CSV records,  tables,  figures,  summary.json"], FILL2, INK2)
    arrow(ax, 2.6, 5.0, 3.2, 5.0)
    arrow(ax, 5.7, 5.0, 6.3, 5.0)
    # graph.hpp and heaps.hpp are used by all three algorithm modules
    for x in (4.45, 7.55):
        ax.plot([x, x], [4.2, 3.95], color=INK2, linewidth=1.0)
    ax.plot([1.45, 7.55], [3.95, 3.95], color=INK2, linewidth=1.0)
    for x in (1.45, 4.55, 7.55):
        arrow(ax, x, 3.95, x, 3.7)
    # the driver calls the algorithm modules
    ax.plot([1.45, 1.45, 9.1, 9.1], [2.0, 1.7, 1.7, 4.4], color=INK2, linewidth=1.0)
    for x in (4.55, 7.55):
        ax.plot([x, x], [2.0, 1.7], color=INK2, linewidth=1.0)
    arrow(ax, 9.1, 4.4, 9.4, 4.4)
    arrow(ax, 10.65, 3.1, 10.65, 2.5)
    arrow(ax, 9.4, 0.8, 8.8, 0.8)
    fig.savefig(os.path.join(FIG, "fig_architecture.png"), dpi=200, bbox_inches="tight")
    fig.savefig(os.path.join(FIG, "fig_architecture.pdf"), bbox_inches="tight")


if __name__ == "__main__":
    main()
