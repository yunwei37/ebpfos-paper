"""Case study 1 figure: one eBPF OS guest against two native guests (jobs 3426 and 3429); python figures/vmcompare.py writes figures/vmcompare.pdf."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ONE, TWO = "#2a78d6", "#eb6834"
CHANGE = ([0.353, 0.303, 1.028], [71.288, 170.592])
MEMORY = ([958.31, 934.71, 879.38], [2347.21, 2352.60])
TPS_K = ([9.08754, 7.41938], [5.85250, 3.92243])

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42})


def panel(ax, data, ylabel, title, fmt, log=False, ylim=None, yticks=None):
    one, two = data
    m1, m2 = float(np.mean(one)), float(np.mean(two))
    err1 = [[m1 - min(one)], [max(one) - m1]]
    err2 = [[m2 - min(two)], [max(two) - m2]]
    ax.bar([0], [m1], width=0.52, color=ONE, yerr=err1, capsize=2.5,
           error_kw={"elinewidth": 0.8, "capthick": 0.8, "ecolor": "#222222"},
           label="1 eBPF OS VM (scoped zeroing)", zorder=2)
    ax.bar([1], [m2], width=0.52, color=TWO, yerr=err2, capsize=2.5,
           error_kw={"elinewidth": 0.8, "capthick": 0.8, "ecolor": "#222222"},
           label="2 native VMs (reboot to zero)", zorder=2)
    if log:
        ax.set_yscale("log")
    if ylim is not None:
        ax.set_ylim(*ylim)
    if yticks is not None:
        ax.set_yticks(yticks)
    for x, m, hi in [(0, m1, max(one)), (1, m2, max(two))]:
        y_pos = hi * 1.45 if log else hi + (ylim[1] - ylim[0]) * 0.045
        ax.text(x, y_pos, fmt(m), ha="center", va="bottom", fontsize=6.8)
    ax.set_xlim(-0.62, 1.62)
    ax.set_xticks([0, 1], ["ours", "native"], fontsize=7)
    ax.set_ylabel(ylabel, labelpad=2)
    ax.set_title(title, fontsize=7.6, loc="left", pad=3)
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)


fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(3.33, 1.48))
panel(a1, CHANGE, "seconds", "(a) activation", lambda v: f"{v:.2f}s" if v < 10 else f"{v:.0f}s",
      log=True, ylim=(0.1, 1200), yticks=[0.1, 1, 10, 100])
panel(a2, MEMORY, "MiB", "(b) guest RAM", lambda v: f"{v:.0f}", ylim=(0, 2950), yticks=[0, 1000, 2000])
panel(a3, TPS_K, "thousand TPS", "(c) PostgreSQL", lambda v: f"{v:.1f}K", ylim=(0, 12.2), yticks=[0, 5, 10])

handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=6.8,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.9, columnspacing=0.9, handletextpad=0.35)
fig.tight_layout(rect=(0, 0, 1, 0.88), w_pad=0.55)
fig.savefig(HERE / "vmcompare.pdf")
