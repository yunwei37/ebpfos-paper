"""RQ4 figure: services at once under each version (jobs 3399 and 3404); python3 figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
WINDOWS = ["original", "whole machine", "one scope", "original again"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
# job 3399: throughput (TPS or requests/s) per window
EXT4 = {"PG": [404.33, 408.30, 409.53, 445.45],
        "HTTP": [18542.7, 18820.5, 18465.0, 20367.0],
        "SET": [4369.6, 3705.8, 4800.8, 4799.2],
        "GET": [4595.6, 4304.3, 5042.6, 5043.1]}
# job 3404: elapsed seconds per window
ALLOC = {"LLVM": [355.70, 242.93, 266.19, 244.30],
         "npm": [128.20, 91.42, 88.52, 89.52]}

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 7, "axes.linewidth": 0.5, "pdf.fonttype": 42})

def panel(ax, data, ylabel, title):
    names = list(data)
    w = 0.19
    for wi, (wname, color) in enumerate(zip(WINDOWS, COLORS)):
        xs = [i + (wi - 1.5) * (w + 0.02) for i in range(len(names))]
        ys = [data[n][wi] / data[n][0] for n in names]
        ax.bar(xs, ys, width=w, color=color, label=wname, zorder=2)
    ax.axhline(1.0, color="#52514e", linewidth=0.6, linestyle=(0, (3, 2)), zorder=3)
    ax.set_xticks(range(len(names)), names)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=7, loc="left", pad=3)
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.5), gridspec_kw={"width_ratios": [2, 1.0]})
panel(a1, EXT4, "throughput / original", "(a) upstream ext4")
a1.set_ylim(0.8, 1.12)
panel(a2, ALLOC, "time / original", "(b) allocator")
a2.set_ylim(0.6, 1.05)
handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.01),
           handlelength=0.9, columnspacing=0.7, handletextpad=0.4)
fig.tight_layout(rect=(0, 0.09, 1, 1), w_pad=0.6)
fig.savefig(HERE / "compose.pdf")
