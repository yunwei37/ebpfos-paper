"""Case study 1 figure: one eBPF OS guest against two Native guests (jobs 3426 and 3429); python3 figures/vmcompare.py writes figures/vmcompare.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ONE, TWO = "#2a78d6", "#eb6834"
# seconds to change the setting for PostgreSQL: publication in one guest; restart of its own guest
CHANGE = ([0.353, 0.303, 1.028], [71.288, 170.592])
# mean RSS of the guest processes during the window, MiB
MEMORY = ([958.31, 934.71, 879.38], [2347.21, 2352.60])
# PostgreSQL TPS
TPS = ([9087.54, 7419.38], [5852.50, 3922.43])

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.5, "pdf.fonttype": 42})

def panel(ax, data, ylabel, title, log=False):
    one, two = data
    xs1 = list(range(len(one)))
    xs2 = [len(one) + 0.6 + i for i in range(len(two))]
    ax.bar(xs1, one, width=0.7, color=ONE, label="one guest, zeroing for PostgreSQL only", zorder=2)
    ax.bar(xs2, two, width=0.7, color=TWO, label="two Native guests", zorder=2)
    if log:
        ax.set_yscale("log")
    ax.set_xticks([])
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=7, loc="left", pad=3)
    ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)

fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(3.33, 1.3))
panel(a1, CHANGE, "seconds", "(a) enable zeroing", log=True)
panel(a2, MEMORY, "MiB", "(b) memory")
panel(a3, TPS, "transactions/s", "(c) PostgreSQL")
handles, labels = a1.get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.01),
           handlelength=0.9, columnspacing=1.0, handletextpad=0.4)
fig.tight_layout(rect=(0, 0.1, 1, 1), w_pad=0.5)
fig.savefig(HERE / "vmcompare.pdf")
