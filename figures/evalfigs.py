"""Evaluation figures from verified paper numbers; python figures/evalfigs.py writes coverage.pdf, fastpath.pdf, switching.pdf, and usecases.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
BLUE = "#1d63dc"
RED = "#dc382c"
TEAL = "#16a370"
GRAY = "#8c939d"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 9.0,
    "axes.labelsize": 9.0,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.6,
    "axes.linewidth": 0.7,
    "pdf.fonttype": 42,
    "hatch.linewidth": 0.5,
})


def tidy(ax, grid="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.4, width=0.6)
    if grid == "y":
        ax.yaxis.grid(True, color="#e5e7eb", linewidth=0.55, zorder=0)
    else:
        ax.xaxis.grid(True, color="#e5e7eb", linewidth=0.55, zorder=0)


# 1. Coverage (Figure 3): keep horizontal stacked bar layout, enlarge fonts + show 91.8% replaceable
CONF = ["minimal", "network", "file systems", "isolation"]
VERIFIED = [15540, 18794, 20539, 20980]
TRUSTED = [6676, 8072, 10198, 10711]
LIVE = [20117, 24327, 28132, 29094]
SHARE = ["69.9%", "70.0%", "66.8%", "66.2%"]

fig, ax = plt.subplots(figsize=(3.33, 1.56))
ys = list(range(len(CONF)))[::-1]
b1 = ax.barh(ys, [v / 1000 for v in VERIFIED], color=BLUE, height=0.64, label="verified (eBPF)", zorder=2)
b2 = ax.barh(ys, [t / 1000 for t in TRUSTED], left=[v / 1000 for v in VERIFIED], color=TEAL, height=0.64,
             label="trusted (eBPF)", zorder=2)
s1 = ax.scatter([l / 1000 for l in LIVE], ys, marker="|", s=190, color="#111827", linewidths=1.8,
                label="live replaceable (91.8%)", zorder=3)
for y, v, s in zip(ys, VERIFIED, SHARE):
    ax.text(v / 2000, y, s, ha="center", va="center", color="white", fontsize=8.8, fontweight="bold", zorder=4)
ax.set_yticks(ys, CONF, fontsize=8.9)
ax.set_xlabel("C function definitions (thousands)", fontsize=9.1)
ax.set_xlim(0, 33.5)
tidy(ax, grid="x")
ax.legend(handles=[b1, b2, s1], loc="lower center", ncol=3, frameon=False, fontsize=8.2,
          bbox_to_anchor=(0.48, 1.0), handlelength=0.95, columnspacing=0.55, handletextpad=0.28, markerscale=0.85)
fig.tight_layout(pad=0.22)
fig.savefig(HERE / "coverage.pdf")

# 2. Live subsystem replacement (Figure 4): (a) switch latency vs VM reboot, (b) p99 normalized to steady native ceiling
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.74), gridspec_kw={"width_ratios": [1.05, 1.35]})

# (a) Switch time in ms (log scale): virtio-net 0.05 ms, fair sched 0.21 ms vs VM reboot 121,000 ms (121 s)
sw_labels = ["virtio\ndriver", "fair\nsched", "VM\nreboot"]
sw_ms = [0.05, 0.21, 121000.0]
sw_cols = [BLUE, BLUE, RED]
a1.bar([0, 1, 2], sw_ms, width=0.56, color=sw_cols, zorder=2)
a1.set_yscale("log")
a1.set_ylim(0.01, 4e6)
a1.set_yticks([0.1, 10, 1000, 100000], ["0.1ms", "10ms", "1s", "100s"], fontsize=7.9)
a1.text(0, 0.05 * 2.1, "0.05ms", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color=BLUE)
a1.text(1, 0.21 * 2.1, "0.21ms", ha="center", va="bottom", fontsize=7.9, fontweight="bold", color=BLUE)
a1.text(2, 121000 * 1.9, "121s", ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=RED)
a1.set_xticks([0, 1, 2], sw_labels, fontsize=8.0)
a1.set_title("(a) Switch time", fontsize=8.9, fontweight="bold", loc="left", pad=4)
tidy(a1)

# (b) p99 latency within 100ms of 100 live scheduler switches vs steady native p99 (1.0x ceiling)
# Exact values: Postgres 218 vs 281 ms (0.776x), nginx 8.6 vs 12.9 ms (0.667x), Redis SET 34.2 vs 57.1 ms (0.599x)
apps = ["Postgres", "nginx", "Redis\nSET"]
ratios = [218.0 / 281.0, 8.6 / 12.9, 34.2 / 57.1]
raw_lbls = ["218ms\n(vs 281)", "8.6ms\n(vs 12.9)", "34.2ms\n(vs 57.1)"]
xs_b = [0, 1, 2]
a2.bar(xs_b, [1.0, 1.0, 1.0], width=0.58, color="#f3f4f6", edgecolor=GRAY, linewidth=0.7,
       linestyle=(0, (2, 1.5)), label="steady native p99 (1.0x)", zorder=1)
a2.bar(xs_b, ratios, width=0.58, color=BLUE, label="100ms around switch", zorder=2)
a2.axhline(1.0, color="#374151", linewidth=0.85, linestyle=(0, (3, 2)), zorder=3)
for x, r, rl in zip(xs_b, ratios, raw_lbls):
    a2.text(x, r / 2, f"{r:.2f}x", ha="center", va="center", color="white", fontsize=8.2, fontweight="bold", zorder=4)
    a2.text(x, 1.04, rl, ha="center", va="bottom", fontsize=7.4, color="#374151")
a2.set_ylim(0, 1.42)
a2.set_yticks([0.0, 0.5, 1.0], ["0", "0.5x", "1.0x"])
a2.set_xticks(xs_b, apps, fontsize=8.2)
a2.set_ylabel("norm. p99 latency", labelpad=1.5)
a2.set_title("(b) Tail latency (0 spikes)", fontsize=8.9, fontweight="bold", loc="left", pad=4)
tidy(a2)

h2, l2 = a2.get_legend_handles_labels()
fig.legend(h2, l2, loc="upper center", ncol=2, frameon=False, fontsize=8.1,
           bbox_to_anchor=(0.53, 1.01), handlelength=0.95, columnspacing=0.8, handletextpad=0.3)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.89), w_pad=0.5)
fig.savefig(HERE / "switching.pdf")

# 3. Use cases (Figure 7): (a) Global scheduler wakeup conflicts vs eBPF OS per-cgroup selection, (b) Agent workspaces
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.88), gridspec_kw={"width_ratios": [1.58, 0.92]})

# Exact verified numbers:
# Global v2 (best for PG): PG +15.6%, Redis SET -14.1%, Redis GET -43.0%
# Global v1 (best for Redis): Redis SET +478% (capped cleanly at +108 with break), Redis GET +91.3%, nginx -21.6%
# eBPF OS (per service): PG +15.6%, Redis SET +478%, Redis GET +91.3%, nginx +37.4% (0 regressions)
a1.axhline(0.0, color="#1f2937", linewidth=0.8, zorder=3)

# Group positions: 0 = Global v2, 1 = Global v1, 2.08 = eBPF OS
# Plot bars in each group:
# Group 0 (Global v2): PG +15.6, Redis SET -14.1, Redis GET -43.0
g0_x = [-0.22, 0.0, 0.22]
g0_v = [15.6, -14.1, -43.0]
g0_c = [GRAY, RED, RED]
a1.bar(g0_x, g0_v, width=0.20, color=g0_c, zorder=2)
a1.text(-0.22, 18, "+16%", ha="center", va="bottom", fontsize=7.2, color="#374151")
a1.text(0.18, -45, "-43%", ha="center", va="top", fontsize=7.8, fontweight="bold", color=RED)

# Group 1 (Global v1): Redis SET +478% (capped at 105), Redis GET +91.3%, nginx -21.6%
g1_x = [0.78, 1.00, 1.22]
g1_v = [105.0, 91.3, -21.6]
g1_c = [GRAY, GRAY, RED]
a1.bar(g1_x, g1_v, width=0.20, color=g1_c, zorder=2)
a1.text(0.78, 108, "+478%", ha="center", va="bottom", fontsize=7.4, fontweight="bold", color="#374151")
a1.text(1.22, -24, "-22%", ha="center", va="top", fontsize=7.8, fontweight="bold", color=RED)

# Group 2 (eBPF OS per cgroup): PG +15.6%, Redis SET +478% (capped at 105), Redis GET +91.3%, nginx +37.4%
g2_x = [1.80, 1.98, 2.16, 2.34]
g2_v = [15.6, 105.0, 91.3, 37.4]
a1.bar(g2_x, g2_v, width=0.16, color=BLUE, zorder=2)
a1.text(1.98, 108, "+478%", ha="center", va="bottom", fontsize=7.5, fontweight="bold", color=BLUE)
a1.text(2.26, 93, "+91%", ha="center", va="bottom", fontsize=7.3, fontweight="bold", color=BLUE)
a1.text(2.07, -16, "0 loss", ha="center", va="top", fontsize=7.6, fontweight="bold", color=BLUE)

a1.set_xlim(-0.46, 2.56)
a1.set_ylim(-64, 134)
a1.set_yticks([-50, 0, 50, 100], ["-50%", "0%", "+50%", "+100%"], fontsize=7.9)
a1.set_xticks([0.0, 1.0, 2.07], ["Global\nv2", "Global\nv1", "eBPF OS\nper svc"], fontsize=8.0)
a1.set_ylabel("throughput change", labelpad=1)
a1.set_title("(a) Wakeup policy conflict", fontsize=8.8, fontweight="bold", loc="left", pad=4)
tidy(a1)

# (b) Agent workspaces: OverlayFS (25.94K) vs eBPF OS custom lookup (46.165K) -> 1.78x
ws_vals = [25.940, 46.165]
a2.bar([0, 1.0], ws_vals, color=[GRAY, BLUE], width=0.52, zorder=2)
a2.text(0, 25.94 + 1.5, "25.9K", ha="center", va="bottom", fontsize=8.0, color="#374151")
a2.text(1.0, 46.165 + 1.5, "46.2K", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=BLUE)
a2.text(0.5, 0.93, "1.8x faster", transform=a2.transAxes, ha="center", va="top",
        fontsize=8.0, fontweight="bold", color=BLUE,
        bbox={"boxstyle": "round,pad=0.18", "facecolor": "#eff6ff", "edgecolor": "#93c5fd", "linewidth": 0.6})
a2.set_xlim(-0.48, 1.48)
a2.set_ylim(0, 62)
a2.set_yticks([0, 20, 40, 60])
a2.set_xticks([0, 1.0], ["Overlay\nFS", "eBPF\nOS"], fontsize=8.1)
a2.set_ylabel("workspaces/s (K)", labelpad=1)
a2.set_title("(b) Sandboxes", fontsize=8.8, fontweight="bold", loc="left", pad=4)
tidy(a2)

leg7 = [
    Patch(facecolor=RED, label="Peer regression"),
    Patch(facecolor=GRAY, label="Global gain / baseline"),
    Patch(facecolor=BLUE, label="eBPF OS"),
]
fig.legend(handles=leg7, loc="upper center", ncol=3, frameon=False, fontsize=8.0,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.9, columnspacing=0.65, handletextpad=0.28)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.89), w_pad=0.55)
fig.savefig(HERE / "usecases.pdf")

# 4. Fast paths (Figure 8): Native (1.0x) vs prototype (trusted) vs verified TCP fast paths
SVC = ["BIND", "Unbound", "Apache", "Memcached\nGET", "Redis\nGET"]
NAT_V = [1.0, 1.0, 1.0, 1.0, 1.0]
TR = [11.1, 8.0, 7.2, 2.2, 2.4]
VE = [14.0, 11.6, 11.0, 2.9, 2.5]

fig, ax = plt.subplots(figsize=(3.33, 1.66))
xs = list(range(len(SVC)))
w = 0.25
p_na = ax.bar([x - w for x in xs], NAT_V, width=w, color=GRAY, label="native (1.0x)", zorder=2)
p_tr = ax.bar(xs, TR, width=w, color=TEAL, label="prototype (trusted)", zorder=2)
p_ve = ax.bar([x + w for x in xs], VE, width=w, color=BLUE, label="verified (eBPF OS)", zorder=2)

for x, v in zip(xs, VE):
    ax.text(x + w, v + 0.35, f"{v:.1f}x", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=BLUE)

ax.axhline(1.0, color="#4b5563", linewidth=0.7, linestyle=(0, (3, 2)), zorder=3)
ax.set_xticks(xs, SVC, fontsize=8.5)
ax.set_ylabel("throughput vs. native", fontsize=9.0)
ax.set_ylim(0, 17.2)
ax.set_yticks([0, 5, 10, 15], ["0", "5x", "10x", "15x"])
tidy(ax)
ax.legend(handles=[p_na, p_tr, p_ve], loc="upper right", frameon=False, fontsize=8.1, handlelength=1.0, labelspacing=0.25)
fig.tight_layout(pad=0.22)
fig.savefig(HERE / "fastpath.pdf")
print("all evalfigs written")
