"""Resolving policy conflicts across co-located workloads: (a) fair scheduler wakeup conflict vs Native Linux (0%), (b) TCP congestion control by port (HTTP p99 latency vs Native CUBIC baseline); python figures/compose.py writes figures/compose.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
BLUE = "#1d63dc"
RED = "#dc382c"
GRAY = "#8c939d"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9.2,
    "axes.labelsize": 9.2,
    "xtick.labelsize": 8.6,
    "ytick.labelsize": 8.6,
    "axes.linewidth": 0.7,
    "pdf.fonttype": 42,
})


def tidy(ax):
    ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.55, zorder=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.4, width=0.6)


fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.84), gridspec_kw={"width_ratios": [1.52, 0.96]})

# (a) Fair scheduler wakeup conflict relative to Native Linux baseline (0%)
# Verified numbers:
# Global v2: PG +15.6%, Redis SET -14.1%, Redis GET -43.0%
# Global v1: Redis SET +478% (capped cleanly at +105), Redis GET +91.3%, nginx -21.6%
# eBPF OS (per cgroup): PG +15.6%, Redis SET +478%, Redis GET +91.3%, nginx +37.4% (zero regressions)
a1.axhline(0.0, color="#1f2937", linewidth=0.85, zorder=3)

g0_x = [-0.20, 0.02, 0.24]
a1.bar(g0_x, [15.6, -14.1, -43.0], width=0.20, color=[GRAY, RED, RED], zorder=2)
a1.text(-0.06, 19, "+16%", ha="right", va="bottom", fontsize=7.1, color="#374151")
a1.text(0.24, -45, "-43%", ha="center", va="top", fontsize=8.1, fontweight="bold", color=RED)

g1_x = [0.88, 1.11, 1.34]
a1.bar(g1_x, [105.0, 91.3, -21.6], width=0.20, color=[GRAY, GRAY, RED], zorder=2)
a1.text(0.88, 109, "+478%", ha="center", va="bottom", fontsize=7.7, fontweight="bold", color="#374151")
a1.text(1.24, -25, "-22%", ha="left", va="top", fontsize=8.0, fontweight="bold", color=RED)

g2_x = [1.94, 2.16, 2.38, 2.64]
a1.bar(g2_x, [15.6, 105.0, 91.3, 37.4], width=0.18, color=BLUE, zorder=2)
a1.text(2.16, 109, "+478%", ha="center", va="bottom", fontsize=7.7, fontweight="bold", color=BLUE)
a1.text(2.53, 40, "+37%", ha="left", va="bottom", fontsize=7.4, fontweight="bold", color=BLUE)

# Explicit visual break slashes on the two bars capped at +105% (actual +478%)
for bx, hw in [(0.88, 0.12), (2.16, 0.11)]:
    a1.plot([bx - hw, bx + hw], [94.0, 99.0], color="white", linewidth=2.1, zorder=4)
    a1.plot([bx - hw, bx + hw], [91.5, 96.5], color="#1f2937", linewidth=0.75, zorder=5)
    a1.plot([bx - hw, bx + hw], [96.5, 101.5], color="#1f2937", linewidth=0.75, zorder=5)

# Clean per-bar service tags placed on the uncluttered side of y=0
bar_tags = [
    (-0.20, 15.6, "PG"), (0.02, -14.1, "SET"), (0.24, -43.0, "GET"),
    (0.88, 105.0, "SET"), (1.11, 91.3, "GET"), (1.34, -21.6, "ngx"),
    (1.94, 15.6, "PG"), (2.16, 105.0, "SET"), (2.38, 91.3, "GET"), (2.64, 37.4, "ngx"),
]
for bx, bv, bname in bar_tags:
    if bv >= 0:
        a1.text(bx, -4.5, bname, ha="center", va="top", rotation=90, fontsize=6.6, color="#374151")
    else:
        a1.text(bx, 4.5, bname, ha="center", va="bottom", rotation=90, fontsize=6.6, color="#374151")

a1.set_xlim(-0.84, 3.14)
a1.set_ylim(-64, 134)
a1.set_yticks([-50, 0, 50, 100], ["-50%", "0%\n(native)", "+50%", "+100%"], fontsize=7.9)
a1.set_xticks([0.0, 1.11, 2.26], ["Global\nenqueue", "Global\nwaker", "eBPF\nOS"], fontsize=8.1)
a1.set_ylabel("vs. native Linux", labelpad=1)
a1.set_title("(a) Wakeup conflict", fontsize=9.0, fontweight="bold", loc="left", pad=5)
tidy(a1)

# (b) Congestion control by port: HTTP p99 latency under Native CUBIC (10.8s) vs eBPF OS BBR by port (1.2s)
xs_b = [0.0, 1.05]
vals_b = [10.8, 1.2]
a2.bar(xs_b, vals_b, width=0.52, color=[GRAY, BLUE], zorder=2)
a2.text(0.0, 10.8 + 0.4, "10.8s", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#374151")
a2.text(1.05, 1.2 + 0.4, "1.2s", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=BLUE)
a2.set_xlim(-0.50, 1.55)
a2.set_ylim(0, 13.4)
a2.set_yticks([0, 5, 10], ["0", "5s", "10s"])
a2.set_xticks(xs_b, ["Native\nCUBIC", "eBPF\nOS"], fontsize=8.4)
a2.set_ylabel("HTTP p99 latency", labelpad=1.5)
a2.set_title("(b) TCP by port", fontsize=9.0, fontweight="bold", loc="left", pad=5)
tidy(a2)

leg = [
    Patch(facecolor=RED, label="Peer regression"),
    Patch(facecolor=GRAY, label="Native / global"),
    Patch(facecolor=BLUE, label="eBPF OS"),
]
fig.legend(handles=leg, loc="upper center", ncol=3, frameon=False, fontsize=8.3,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.9, columnspacing=0.7, handletextpad=0.3)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.88), w_pad=0.52)
fig.savefig(HERE / "compose.pdf")
print("compose.pdf written")
