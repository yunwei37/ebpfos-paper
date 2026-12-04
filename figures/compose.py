"""Services in four intervals of one boot: (a) upstream ext4 for nginx's cgroup, (b) the BPF map ID allocator change for the build's cgroup; python3 figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INTERVALS = ["original", "whole machine", "one cgroup", "original again"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#8a8986"]
HATCH = ["", "//", "", ".."]
# (a) throughput in four intervals of one boot
EXT4 = {"PostgreSQL": [404.33, 408.30, 409.53, 445.45],
        "HTTP": [18542.7, 18820.5, 18465.0, 20367.0],
        "Redis\nSET": [4369.6, 3705.8, 4800.8, 4799.2],
        "Redis\nGET": [4595.6, 4304.3, 5042.6, 5043.1]}
# (b) seconds in four intervals of one boot
ALLOC = {"LLVM\nbuild": [355.70, 242.93, 266.19, 244.30],
         "npm\nsuite": [128.20, 91.42, 88.52, 89.52]}

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42, "hatch.linewidth": 0.5})


def tidy(ax):
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.7), gridspec_kw={"width_ratios": [2.4, 1]})
w = 0.19
for wi, (name, color, hatch) in enumerate(zip(INTERVALS, COLORS, HATCH)):
    xs = [i + (wi - 1.5) * (w + 0.02) for i in range(len(EXT4))]
    a1.bar(xs, [v[wi] / v[0] for v in EXT4.values()], width=w, color=color, hatch=hatch,
           edgecolor="white", linewidth=0.3, label=name, zorder=2)
    xs2 = [i + (wi - 1.5) * (w + 0.02) for i in range(len(ALLOC))]
    a2.bar(xs2, list(v[wi] for v in ALLOC.values()), width=w, color=color, hatch=hatch,
           edgecolor="white", linewidth=0.3, zorder=2)
a1.axhline(1.0, color="#52514e", linewidth=0.6, linestyle=(0, (3, 2)), zorder=3)
a1.set_xticks(range(len(EXT4)), list(EXT4), fontsize=6)
a1.set_ylabel("relative\nthroughput")
a1.set_ylim(0, 1.15)
a1.set_title("(a) upstream ext4", fontsize=8, loc="left", pad=2)
tidy(a1)
a2.set_xticks(range(len(ALLOC)), list(ALLOC), fontsize=6)
a2.set_ylabel("seconds")
a2.set_title("(b) allocator", fontsize=8, loc="left", pad=2)
tidy(a2)
handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 1.0),
           handlelength=1.0, columnspacing=0.8, handletextpad=0.3)
fig.tight_layout(rect=(0, 0, 1, 0.86), w_pad=0.8)
fig.savefig(HERE / "compose.pdf")
