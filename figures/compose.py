"""Per-service composition figure: (a) four sequential intervals of upstream ext4 scoped to nginx's cgroup, (b) five-round paired duration delta of the BPF map ID allocator change across workloads; python figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
INTERVALS = ["1: initial", "2: global", "3: nginx cgroup", "4: restored"]
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#8a8986"]
HATCH = ["", "///", "", "\\\\\\"]
# (a) throughput across four sequential intervals of one boot (normalized to restored warm baseline)
EXT4 = {"Postgres": [404.33, 408.30, 409.53, 445.45],
        "HTTP": [18542.7, 18820.5, 18465.0, 20367.0],
        "Redis\nSET": [4369.6, 3705.8, 4800.8, 4799.2],
        "Redis\nGET": [4595.6, 4304.3, 5042.6, 5043.1]}
# (b) paired duration change (seconds) under global allocator change (5 paired rounds; <0 is faster, >0 is slower)
ALLOC_DELTA = [("LLVM\nbuild", -40.9), ("kernel\nbuild", -1.57), ("npm\nsuite", +19.2)]

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.6, "axes.labelsize": 8.5, "xtick.labelsize": 7.8, "ytick.labelsize": 7.8,
                     "axes.linewidth": 0.65, "pdf.fonttype": 42, "hatch.linewidth": 0.45})


def tidy(ax):
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.2, width=0.55)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.70), gridspec_kw={"width_ratios": [1.85, 1.15]})
w = 0.18
for wi, (name, color, hatch) in enumerate(zip(INTERVALS, COLORS, HATCH)):
    xs = [i * 1.06 + (wi - 1.5) * (w + 0.02) for i in range(len(EXT4))]
    # normalize to interval 0 so values match 1.0 initial reference
    a1.bar(xs, [v[wi] / v[0] for v in EXT4.values()], width=w, color=color, hatch=hatch,
           edgecolor="white", linewidth=0.3, label=name, zorder=2)
a1.axhline(1.0, color="#52514e", linewidth=0.65, linestyle=(0, (3, 2)), zorder=3)
a1.set_xticks([i * 1.06 for i in range(len(EXT4))], list(EXT4), fontsize=7.3)
a1.set_ylabel("norm. throughput", fontsize=8.4)
a1.set_ylim(0, 1.24)
a1.set_yticks([0.0, 0.5, 1.0])
a1.set_title("(a) ext4 per cgroup", fontsize=8.4, loc="left", pad=2.5)
tidy(a1)

xs_b = [0.0, 1.05, 2.10]
deltas = [d for _, d in ALLOC_DELTA]
b_colors = ["#1baf7a" if d < 0 else "#eb6834" for d in deltas]
a2.bar(xs_b, deltas, width=0.52, color=b_colors, zorder=2)
a2.axhline(0.0, color="#222222", linewidth=0.65, zorder=3)
for x, d in zip(xs_b, deltas):
    va = "top" if d < 0 else "bottom"
    off = -2.8 if d < 0 else 2.2
    lbl = f"{d:+.1f}s" if abs(d) >= 10 else f"{d:+.2f}s"
    a2.text(x, d + off, lbl, ha="center", va=va, fontsize=7.4)
a2.set_xlim(-0.52, 2.62)
a2.set_ylim(-60, 36)
a2.set_yticks([-40, 0, 20])
a2.set_xticks(xs_b, [n for n, _ in ALLOC_DELTA], fontsize=7.3)
a2.set_ylabel(r"$\Delta$ time (s)", fontsize=8.4, labelpad=1)
a2.set_title(r"(b) alloc $\Delta$time", fontsize=8.4, loc="left", pad=2.5)
tidy(a2)

handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=4, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, 1.01),
           handlelength=0.85, columnspacing=0.55, handletextpad=0.28)
fig.tight_layout(pad=0.25, rect=(0, 0, 1, 0.88), w_pad=0.55)
fig.savefig(HERE / "compose.pdf")
