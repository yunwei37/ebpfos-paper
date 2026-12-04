"""Per-service composition figure: (a) four sequential intervals of upstream ext4 scoped to nginx's cgroup, (b) five-round paired duration delta of the BPF map ID allocator change across workloads; python figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INTERVALS = ["1: initial", "2: global", "3: nginx cgroup", "4: restored"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#8a8986"]
HATCH = ["", "//", "", ".."]
# (a) throughput across four sequential intervals of one boot (normalized to restored warm baseline)
EXT4 = {"Postgres": [404.33, 408.30, 409.53, 445.45],
        "HTTP": [18542.7, 18820.5, 18465.0, 20367.0],
        "Redis\nSET": [4369.6, 3705.8, 4800.8, 4799.2],
        "Redis\nGET": [4595.6, 4304.3, 5042.6, 5043.1]}
# (b) paired duration change (seconds) under global allocator change (5 paired rounds; <0 is faster, >0 is slower)
ALLOC_DELTA = [("LLVM\nbuild", -40.9), ("kernel\nbuild", -1.57), ("npm\nsuite", +19.2)]

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42, "hatch.linewidth": 0.5})


def tidy(ax):
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.74), gridspec_kw={"width_ratios": [2.05, 1.05]})
w = 0.19
for wi, (name, color, hatch) in enumerate(zip(INTERVALS, COLORS, HATCH)):
    xs = [i + (wi - 1.5) * (w + 0.02) for i in range(len(EXT4))]
    # normalize to interval 0 so values match 1.0 initial reference
    a1.bar(xs, [v[wi] / v[0] for v in EXT4.values()], width=w, color=color, hatch=hatch,
           edgecolor="white", linewidth=0.3, label=name, zorder=2)
a1.axhline(1.0, color="#52514e", linewidth=0.6, linestyle=(0, (3, 2)), zorder=3)
a1.set_xticks(range(len(EXT4)), list(EXT4), fontsize=6.4)
a1.set_ylabel("norm. throughput", fontsize=7.5)
a1.set_ylim(0, 1.22)
a1.set_yticks([0.0, 0.5, 1.0])
a1.set_title("(a) scoped ext4 (4 windows)", fontsize=7.6, loc="left", pad=2)
tidy(a1)

xs_b = range(len(ALLOC_DELTA))
deltas = [d for _, d in ALLOC_DELTA]
b_colors = ["#1baf7a" if d < 0 else "#eb6834" for d in deltas]
a2.bar(xs_b, deltas, width=0.54, color=b_colors, zorder=2)
a2.axhline(0.0, color="#222222", linewidth=0.6, zorder=3)
for x, d in zip(xs_b, deltas):
    va = "top" if d < 0 else "bottom"
    off = -2.5 if d < 0 else 2.0
    lbl = f"{d:+.1f}s" if abs(d) >= 10 else f"{d:+.2f}s"
    a2.text(x, d + off, lbl, ha="center", va=va, fontsize=6.4)
a2.set_xlim(-0.55, 2.55)
a2.set_ylim(-56, 33)
a2.set_yticks([-40, 0, 20])
a2.set_xticks(list(xs_b), [n for n, _ in ALLOC_DELTA], fontsize=6.2)
a2.set_ylabel(r"$\Delta$ time (s)", fontsize=7.5, labelpad=1)
a2.set_title(r"(b) alloc $\Delta$time", fontsize=7.6, loc="left", pad=2)
tidy(a2)

handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, fontsize=6.6, bbox_to_anchor=(0.5, 1.0),
           handlelength=0.95, columnspacing=0.65, handletextpad=0.3)
fig.tight_layout(rect=(0, 0, 1, 0.87), w_pad=0.65)
fig.savefig(HERE / "compose.pdf")
