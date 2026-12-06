"""Case study figure: selective slab zeroing on one shared eBPF OS kernel vs splitting workloads into separate VMs; python figures/vmcompare.py writes figures/vmcompare.pdf."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
BLUE = "#1d63dc"
RED = "#dc382c"

CHANGE = ([0.353, 0.303, 1.028], [71.288, 170.592])
MEMORY = ([958.31, 934.71, 879.38], [2347.21, 2352.60])
TPS_K = ([9.08754, 7.41938], [5.85250, 3.92243])

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9.0,
    "axes.labelsize": 8.9,
    "xtick.labelsize": 8.3,
    "ytick.labelsize": 8.3,
    "axes.linewidth": 0.7,
    "pdf.fonttype": 42,
})


def panel(ax, data, ylabel, title, fmt, log=False, ylim=None, yticks=None):
    one, two = data
    m1, m2 = float(np.mean(one)), float(np.mean(two))
    err1 = [[m1 - min(one)], [max(one) - m1]]
    err2 = [[m2 - min(two)], [max(two) - m2]]
    ax.bar([0], [m1], width=0.52, color=BLUE, yerr=err1, capsize=3.0,
           error_kw={"elinewidth": 0.9, "capthick": 0.9, "ecolor": "#1f2937"}, zorder=2)
    ax.bar([1.15], [m2], width=0.52, color=RED, yerr=err2, capsize=3.0,
           error_kw={"elinewidth": 0.9, "capthick": 0.9, "ecolor": "#1f2937"}, zorder=2)
    if log:
        ax.set_yscale("log")
    if ylim is not None:
        ax.set_ylim(*ylim)
    if yticks is not None:
        ax.set_yticks(yticks)
    for x, m, hi, col in [(0, m1, max(one), BLUE), (1.15, m2, max(two), RED)]:
        y_pos = hi * 1.48 if log else hi + (ylim[1] - ylim[0]) * 0.045
        ax.text(x, y_pos, fmt(m), ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=col)
    ax.set_xlim(-0.62, 1.74)
    ax.set_xticks([0, 1.15], ["eBPF\nOS", "2 VMs"], fontsize=8.2)
    ax.set_ylabel(ylabel, labelpad=1.5)
    ax.set_title(title, fontsize=8.8, fontweight="bold", loc="left", pad=4)
    ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.55, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.3, width=0.6)


fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(3.33, 1.72))
panel(a1, CHANGE, "seconds (log)", "(a) Enable", lambda v: f"{v:.2f}s" if v < 10 else f"{v:.0f}s",
      log=True, ylim=(0.1, 1800), yticks=[0.1, 1, 10, 100])
panel(a2, MEMORY, "MiB", "(b) Memory", lambda v: f"{v:.0f}",
      ylim=(0, 3100), yticks=[0, 1000, 2000, 3000])
panel(a3, TPS_K, "K TPS", "(c) Postgres", lambda v: f"{v:.1f}K",
      ylim=(0, 12.2), yticks=[0, 5, 10])

leg = [
    Patch(facecolor=BLUE, label="eBPF OS (per cgroup)"),
    Patch(facecolor=RED, label="Separate VMs (reboot)"),
]
fig.legend(handles=leg, loc="upper center", ncol=2, frameon=False, fontsize=8.3,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.95, columnspacing=0.9, handletextpad=0.35)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.88), w_pad=0.48)
fig.savefig(HERE / "vmcompare.pdf")
print("vmcompare.pdf written")
