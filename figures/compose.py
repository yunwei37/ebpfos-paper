"""Workload composition figure: (a) co-located Redis SET throughput when upgrading ext4 globally vs per cgroup, (b) runtime delta on LLVM build and co-located npm suite; python figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
BLUE = "#1d63dc"
RED = "#dc382c"
GRAY = "#8c939d"
LIGHT_GRAY = "#b8bec6"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9.0,
    "axes.labelsize": 9.0,
    "xtick.labelsize": 8.4,
    "ytick.labelsize": 8.4,
    "axes.linewidth": 0.7,
    "pdf.fonttype": 42,
    "hatch.linewidth": 0.5,
})


def tidy(ax):
    ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.55, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.4, width=0.6)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.82), gridspec_kw={"width_ratios": [1.18, 1.12]})

# (a) Co-located Redis SET throughput across the 4 sequential intervals (K req/s)
# Exact values from paper: 4,370 (initial), 3,706 (global ext4), 4,801 (nginx cgroup), 4,799 (restored)
labels_a = ["Initial", "Global\next4", "eBPF OS\ncgroup", "Restored"]
vals_a = [4.370, 3.706, 4.801, 4.799]
cols_a = [LIGHT_GRAY, RED, BLUE, GRAY]
xs_a = [0, 1, 2, 3]
bars_a = a1.bar(xs_a, vals_a, width=0.62, color=cols_a, edgecolor="white", linewidth=0.4, zorder=2)

a1.axhline(4.799, color="#4b5563", linewidth=0.7, linestyle=(0, (3, 2)), zorder=3)
a1.text(1, 3.706 + 0.14, "3.7K\n(-23%)", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=RED)
a1.text(2, 4.801 + 0.14, "4.8K\n(no loss)", ha="center", va="bottom", fontsize=8.1, fontweight="bold", color=BLUE)

a1.set_xticks(xs_a, labels_a, fontsize=7.9)
a1.set_ylabel("Redis SET (K req/s)", labelpad=2)
a1.set_ylim(0, 6.25)
a1.set_yticks([0, 2, 4, 6])
a1.set_title("(a) Co-located peer (ext4)", fontsize=8.9, fontweight="bold", loc="left", pad=4)
tidy(a1)

# (b) Allocator tuning: LLVM build speedup (-40.9s) vs co-located npm suite regression (+19.2s Global vs -1.0s eBPF OS)
# Exact values from paper: LLVM -40.9s; npm +19.2s under Global vs 88.5s - 89.5s = -1.0s under eBPF OS per cgroup
a2.axhline(0.0, color="#1f2937", linewidth=0.75, zorder=3)
# LLVM target bar
a2.bar([0.0], [-40.9], width=0.48, color=BLUE, zorder=2)
a2.text(0.0, -40.9 - 2.2, "-40.9s\n(faster)", ha="center", va="top", fontsize=8.0, fontweight="bold", color=BLUE)

# Co-located npm: Global (+19.2s slower) vs eBPF OS (-1.0s, insulated)
a2.bar([1.05], [19.2], width=0.42, color=RED, zorder=2)
a2.bar([1.53], [-1.0], width=0.42, color=BLUE, zorder=2)
a2.text(1.05, 19.2 + 2.0, "+19.2s\n(slower)", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color=RED)
a2.text(1.58, -1.0 - 2.2, "-1.0s\n(0 loss)", ha="center", va="top", fontsize=7.9, fontweight="bold", color=BLUE)

a2.set_xlim(-0.48, 1.98)
a2.set_ylim(-64, 38)
a2.set_yticks([-40, 0, 20])
a2.set_xticks([0.0, 1.29], ["LLVM\nbuild", "Co-located\nnpm suite"], fontsize=8.1)
a2.set_ylabel(r"$\Delta$ runtime (s)", labelpad=1)
a2.set_title("(b) Allocator tuning", fontsize=8.9, fontweight="bold", loc="left", pad=4)
tidy(a2)

leg = [
    Patch(facecolor=RED, label="Global update (hurts peer)"),
    Patch(facecolor=BLUE, label="eBPF OS (per cgroup)"),
]
fig.legend(handles=leg, loc="upper center", ncol=2, frameon=False, fontsize=8.3,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.95, columnspacing=0.9, handletextpad=0.35)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.89), w_pad=0.55)
fig.savefig(HERE / "compose.pdf")
print("compose.pdf written")
