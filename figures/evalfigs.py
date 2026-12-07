"""Evaluation figures from verified paper numbers; python figures/evalfigs.py writes coverage.pdf, switching.pdf, usecases.pdf, and fastpath.pdf."""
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
    "font.size": 9.2,
    "axes.labelsize": 9.2,
    "xtick.labelsize": 8.6,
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


# 1. Coverage (Figure 3): keep horizontal stacked bar layout, crisp large fonts
CONF = ["minimal", "network", "file systems", "isolation"]
VERIFIED = [15540, 18794, 20539, 20980]
TRUSTED = [6676, 8072, 10198, 10711]
LIVE = [20117, 24327, 28132, 29094]
SHARE = ["69.9%", "70.0%", "66.8%", "66.2%"]

fig, ax = plt.subplots(figsize=(3.33, 1.58))
ys = list(range(len(CONF)))[::-1]
b1 = ax.barh(ys, [v / 1000 for v in VERIFIED], color=BLUE, height=0.64, label="verified (eBPF)", zorder=2)
b2 = ax.barh(ys, [t / 1000 for t in TRUSTED], left=[v / 1000 for v in VERIFIED], color=TEAL, height=0.64,
             label="trusted (eBPF)", zorder=2)
s1 = ax.scatter([l / 1000 for l in LIVE], ys, marker="|", s=195, color="#111827", linewidths=1.8,
                label="live replaceable (91.8%)", zorder=3)
for y, v, s in zip(ys, VERIFIED, SHARE):
    ax.text(v / 2000, y, s, ha="center", va="center", color="white", fontsize=8.9, fontweight="bold", zorder=4)
ax.set_yticks(ys, CONF, fontsize=9.0)
ax.set_xlabel("C function definitions (thousands)", fontsize=9.2)
ax.set_xlim(0, 33.5)
tidy(ax, grid="x")
ax.legend(handles=[b1, b2, s1], loc="lower center", ncol=3, frameon=False, fontsize=7.9,
          bbox_to_anchor=(0.43, 1.0), handlelength=0.9, columnspacing=0.45, handletextpad=0.25, markerscale=0.82)
fig.tight_layout(pad=0.22)
fig.savefig(HERE / "coverage.pdf")

# 2. Live subsystem replacement (Figure 4): spacious single-panel comparison of live switch time vs kernel reboot baseline
fig, ax = plt.subplots(figsize=(3.33, 1.54))
sw_labels = ["Kernel\nreboot", "ext4 fix\n(load+pub)", "fair sched\n(link switch)", "virtio-net\n(link switch)"]
sw_ms = [121000.0, 87.0, 0.21, 0.05]
sw_cols = [RED, BLUE, BLUE, BLUE]
xs_sw = [0.0, 1.05, 2.10, 3.15]

ax.bar(xs_sw, sw_ms, width=0.54, color=sw_cols, zorder=2)
ax.set_yscale("log")
ax.set_ylim(0.01, 2.5e6)
ax.set_yticks([0.1, 10, 1000, 100000], ["0.1ms", "10ms", "1s", "100s"], fontsize=8.4)

ax.text(0.0, 121000 * 1.8, "121s", ha="center", va="bottom", fontsize=8.6, fontweight="bold", color=RED)
ax.text(1.05, 87.0 * 1.8, "87ms", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=BLUE)
ax.text(2.10, 0.21 * 1.9, "0.21ms", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=BLUE)
ax.text(3.15, 0.05 * 1.9, "0.05ms", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=BLUE)

ax.set_xlim(-0.52, 3.67)
ax.set_xticks(xs_sw, sw_labels, fontsize=8.4)
ax.set_ylabel("switch / downtime", labelpad=2)
tidy(ax)
leg4 = [
    Patch(facecolor=RED, label="Baseline reboot"),
    Patch(facecolor=BLUE, label="eBPF OS live update (0 errors)"),
]
fig.legend(handles=leg4, loc="upper center", ncol=2, frameon=False, fontsize=8.4,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.95, columnspacing=0.9, handletextpad=0.35)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.88))
fig.savefig(HERE / "switching.pdf")

# 3. Use cases (Figure 7): (a) Container verified view vs Native (100%) & gVisor (7.3%), (b) Agent sandboxes vs OverlayFS
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.80), gridspec_kw={"width_ratios": [1.36, 0.98]})

# (a) Container throughput (% of Native Linux = 100% baseline): gVisor nginx 7.3% vs eBPF OS nginx 69.9% & PG 93.3%
a1.axhline(100.0, color="#374151", linewidth=0.85, linestyle=(0, (3, 2)), zorder=3)
a1.text(-0.42, 104.0, "Native (100%)", ha="left", va="bottom", fontsize=7.8, color="#374151")

xs_c = [0.0, 1.08, 2.16]
vals_c = [7.3, 69.9, 93.3]
cols_c = [RED, BLUE, BLUE]
a1.bar(xs_c, vals_c, width=0.56, color=cols_c, zorder=2)
a1.text(0.0, 7.3 + 3.2, "7.3%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=RED)
a1.text(1.08, 69.9 + 3.2, "69.9%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=BLUE)
a1.text(2.16, 103.5, "93.3%", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color=BLUE)

a1.set_xlim(-0.52, 2.70)
a1.set_ylim(0, 126)
a1.set_yticks([0, 50, 100], ["0%", "50%", "100%"])
a1.set_xticks(xs_c, ["gVisor\nnginx", "eBPF OS\nnginx", "eBPF OS\nPG"], fontsize=8.0)
a1.set_ylabel("% of native tput", labelpad=1.5)
a1.set_title("(a) Container view", fontsize=8.9, fontweight="bold", loc="left", pad=5)
tidy(a1)

# (b) Agent sandboxes: OverlayFS baseline (25.9K/s) vs eBPF OS custom lookup (46.2K/s)
ws_vals = [25.940, 46.165]
a2.bar([0.0, 1.08], ws_vals, color=[GRAY, BLUE], width=0.52, zorder=2)
a2.text(0.0, 25.94 + 1.8, "25.9K", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#374151")
a2.text(1.08, 46.165 + 1.8, "46.2K", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=BLUE)
a2.set_xlim(-0.50, 1.58)
a2.set_ylim(0, 58)
a2.set_yticks([0, 20, 40], ["0", "20K", "40K"])
a2.set_xticks([0.0, 1.08], ["Overlay\nFS", "eBPF\nOS"], fontsize=8.1)
a2.set_ylabel("workspaces/s", labelpad=1.5)
a2.set_title("(b) Sandboxes", fontsize=8.9, fontweight="bold", loc="left", pad=5)
tidy(a2)

fig.tight_layout(pad=0.22, w_pad=0.52)
fig.savefig(HERE / "usecases.pdf")

# 4. Fast paths (Figure 8): ONLY Native Linux (1.0x) vs eBPF OS verified fast path across all 6 services!
SVC = ["BIND", "Unbound", "Apache", "nginx", "Memc.\nGET", "Redis\nGET"]
NAT_V = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
VE = [14.0, 11.6, 11.0, 5.7, 2.9, 2.5]

fig, ax = plt.subplots(figsize=(3.33, 1.68))
xs = list(range(len(SVC)))
w = 0.34
p_na = ax.bar([x - w / 2 for x in xs], NAT_V, width=w, color=GRAY, label="Native Linux (1.0x)", zorder=2)
p_ve = ax.bar([x + w / 2 for x in xs], VE, width=w, color=BLUE, label="eBPF OS verified fast path", zorder=2)

for x, v in zip(xs, VE):
    ax.text(x + w / 2, v + 0.38, f"{v:.1f}x", ha="center", va="bottom", fontsize=8.4, fontweight="bold", color=BLUE)

ax.axhline(1.0, color="#4b5563", linewidth=0.75, linestyle=(0, (3, 2)), zorder=3)
ax.set_xticks(xs, SVC, fontsize=8.4)
ax.set_ylabel("throughput vs. native", fontsize=9.1)
ax.set_ylim(0, 16.6)
ax.set_yticks([0, 5, 10, 15], ["0", "5x", "10x", "15x"])
tidy(ax)
fig.legend(handles=[p_na, p_ve], loc="upper center", ncol=2, frameon=False, fontsize=8.4,
           bbox_to_anchor=(0.5, 1.01), handlelength=0.95, columnspacing=0.9, handletextpad=0.35)
fig.tight_layout(pad=0.22, rect=(0, 0, 1, 0.89))
fig.savefig(HERE / "fastpath.pdf")
print("all evalfigs written")
