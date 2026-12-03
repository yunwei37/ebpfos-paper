"""Redis throughput while upstream ext4 runs for the whole machine and for nginx's cgroup alone; python3 figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
WINDOWS = ["original ext4", "upstream ext4,\nwhole machine", "upstream ext4,\nnginx only", "original ext4\nagain"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#8a8986"]
HATCH = ["", "//", "", ".."]
# requests per second in four windows of one boot
REDIS = {"Redis SET": [4369.6, 3705.8, 4800.8, 4799.2],
         "Redis GET": [4595.6, 4304.3, 5042.6, 5043.1]}

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42, "hatch.linewidth": 0.5})

fig, ax = plt.subplots(figsize=(3.33, 1.42))
names = list(REDIS)
w = 0.2
for wi, (wname, color, hatch) in enumerate(zip(WINDOWS, COLORS, HATCH)):
    xs = [i + (wi - 1.5) * (w + 0.02) for i in range(len(names))]
    ys = [REDIS[n][wi] / REDIS[n][0] for n in names]
    ax.bar(xs, ys, width=w, color=color, hatch=hatch, edgecolor="white", linewidth=0.3, label=wname, zorder=2)
ax.set_xticks(range(len(names)), names)
ax.set_ylabel("relative\nthroughput")
ax.set_ylim(0, 1.15)
ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.tick_params(axis="both", length=2, width=0.5)
ax.legend(loc="lower center", ncol=4, frameon=False, fontsize=7, bbox_to_anchor=(0.5, 1.02),
          handlelength=1.0, columnspacing=0.6, handletextpad=0.3)
fig.tight_layout()
fig.subplots_adjust(top=0.72)
fig.savefig(HERE / "compose.pdf")
