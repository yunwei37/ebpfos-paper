"""Evaluation figures from the numbers stated in the paper; python figures/evalfigs.py writes coverage.pdf, fastpath.pdf, switching.pdf and usecases.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8986"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8.8, "axes.labelsize": 8.6, "xtick.labelsize": 8.0, "ytick.labelsize": 8.0,
                     "axes.linewidth": 0.65, "pdf.fonttype": 42, "hatch.linewidth": 0.5})


def tidy(ax, grid="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2.2, width=0.55)
    if grid == "y":
        ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    else:
        ax.xaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)


# 1. Coverage: verified and trusted definitions per configuration, with the live replaceable count
CONF = ["minimal", "network", "file systems", "isolation"]
VERIFIED = [15540, 18794, 20539, 20980]
TRUSTED = [6676, 8072, 10198, 10711]
LIVE = [20117, 24327, 28132, 29094]
SHARE = ["69.9%", "70.0%", "66.8%", "66.2%"]
fig, ax = plt.subplots(figsize=(3.33, 1.40))
ys = list(range(len(CONF)))[::-1]
b1 = ax.barh(ys, [v / 1000 for v in VERIFIED], color=BLUE, height=0.62, label="verified (eBPF)", zorder=2)
b2 = ax.barh(ys, [t / 1000 for t in TRUSTED], left=[v / 1000 for v in VERIFIED], color=GREEN, height=0.62,
             label="trusted (eBPF)", zorder=2)
s1 = ax.scatter([l / 1000 for l in LIVE], ys, marker="|", s=165, color="black", linewidths=1.5,
                label="replaceable at runtime", zorder=3)
for y, v, s in zip(ys, VERIFIED, SHARE):
    ax.text(v / 2000, y, s, ha="center", va="center", color="white", fontsize=8.0, fontweight="bold", zorder=4)
ax.set_yticks(ys, CONF, fontsize=8.2)
ax.set_xlabel("C function definitions (thousands)")
ax.set_xlim(0, 33)
tidy(ax, grid="x")
ax.legend(handles=[b1, b2, s1], loc="lower center", ncol=3, frameon=False, fontsize=7.7,
          bbox_to_anchor=(0.47, 1.0), handlelength=0.95, columnspacing=0.65, handletextpad=0.3, markerscale=0.88)
fig.tight_layout(pad=0.25)
fig.savefig(HERE / "coverage.pdf")

# 2. Fast paths: median paired throughput ratio over native, trusted and verified versions
SVC = ["BIND", "Unbound", "Apache", "Memcached\nGET", "Redis\nGET"]
TR = [11.1, 8.0, 7.2, 2.2, 2.4]
VE = [14.0, 11.6, 11.0, 2.9, 2.5]
fig, ax = plt.subplots(figsize=(3.33, 1.42))
xs = range(len(SVC))
w = 0.38
p_tr = ax.bar([x - w / 2 for x in xs], TR, width=w, color=GREEN, label="trusted", zorder=2)
p_ve = ax.bar([x + w / 2 for x in xs], VE, width=w, color=BLUE, label="verified", zorder=2)
for x, v in zip(xs, VE):
    ax.text(x + w / 2, v + 0.32, f"{v:.1f}$\\times$", ha="center", va="bottom", fontsize=7.8)
line_nat = ax.axhline(1.0, color="#52514e", linewidth=0.75, linestyle=(0, (3, 2)), label="native (1.0$\\times$)", zorder=3)
ax.set_xticks(list(xs), SVC, fontsize=7.9)
ax.set_ylabel("throughput vs. native")
ax.set_ylim(0, 16.6)
ax.set_yticks([0, 5, 10, 15])
tidy(ax)
ax.legend(handles=[p_tr, p_ve, line_nat], loc="upper right", frameon=False, fontsize=7.8, handlelength=1.2)
fig.tight_layout(pad=0.25)
fig.savefig(HERE / "fastpath.pdf")

# 3. Switching the fair class under load: p99 latency within 100 ms of a switch against a native run
APP = ["PostgreSQL", "nginx", "Redis SET"]
NEAR = [218, 8.6, 34.2]
NAT = [281, 12.9, 57.1]
YTICKS = [[0, 100, 200, 300], [0, 5, 10, 15], [0, 20, 40, 60]]
YLIMS = [365, 17.0, 74]
fig, axes = plt.subplots(1, 3, figsize=(3.33, 1.40))
for ax, a, n, s, yt, top in zip(axes, APP, NAT, NEAR, YTICKS, YLIMS):
    ax.bar([0], [n], width=0.56, color=GRAY, label="steady native run", zorder=2)
    ax.bar([1], [s], width=0.56, color=BLUE, label="within 100 ms of switch", zorder=2)
    ax.set_ylim(0, top)
    ax.set_yticks(yt)
    fmt = (lambda v: f"{v:.0f}") if n >= 100 else (lambda v: f"{v:.1f}")
    ax.text(0, n + top * 0.03, fmt(n), ha="center", va="bottom", fontsize=7.8)
    ax.text(1, s + top * 0.03, fmt(s), ha="center", va="bottom", fontsize=7.8)
    ax.set_xlim(-0.6, 1.6)
    ax.set_xticks([0, 1], ["native", "switch"], fontsize=7.8)
    ax.set_title(a, fontsize=8.5, pad=2.5)
    tidy(ax)
axes[0].set_ylabel("p99 latency (ms)")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, frameon=False, fontsize=7.8, bbox_to_anchor=(0.5, 1.01),
           handlelength=1.0, columnspacing=0.85)
fig.tight_layout(pad=0.25, rect=(0, 0, 1, 0.88), w_pad=0.5)
fig.savefig(HERE / "switching.pdf")

# 4. Use cases: wakeup versions for one service, and agent workspaces against OverlayFS
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.70), gridspec_kw={"width_ratios": [1.68, 1.06]})
WK = ["Postgres", "Redis\nSET", "Redis\nGET", "nginx"]
GAIN = [15.6, 478, 91.3, 37.4]
BAR_COLORS = [BLUE, ORANGE, ORANGE, GREEN]
a1.bar(range(4), GAIN, color=BAR_COLORS, width=0.55, zorder=2)
for x, g in enumerate(GAIN):
    a1.text(x, g * 1.18, f"+{g:g}%", ha="center", va="bottom", fontsize=7.5)
a1.set_yscale("log")
a1.set_xlim(-0.56, 3.56)
a1.set_ylim(5, 2200)
a1.set_xticks(range(4), WK, fontsize=7.4)
a1.set_ylabel("throughput gain (%)")
a1.set_title("(a) wakeup variants", fontsize=8.4, loc="left", pad=2.5)
leg_patches = [
    Patch(facecolor=ORANGE, label="v1: waker CPU"),
    Patch(facecolor=BLUE, label="v2: direct enqueue"),
    Patch(facecolor=GREEN, label="v3: prev CPU"),
]
tidy(a1)

ws_vals = [25.940, 46.165]
a2.bar([0, 1.08], ws_vals, color=[GRAY, BLUE], width=0.52, zorder=2)
for x, v in zip([0, 1.08], ws_vals):
    a2.text(x, v + 1.6, f"{v:.1f}K", ha="center", va="bottom", fontsize=7.6)
a2.set_xlim(-0.52, 1.60)
a2.set_ylim(0, 58)
a2.set_xticks([0, 1.08], ["OverlayFS", "custom\nlookup"], fontsize=7.4)
a2.set_ylabel("workspaces/s (K)")
a2.set_title("(b) workspaces", fontsize=8.4, loc="left", pad=2.5)
tidy(a2)
fig.legend(handles=leg_patches, loc="upper center", ncol=3, frameon=False, fontsize=7.5,
           bbox_to_anchor=(0.48, 1.01), handlelength=0.85, columnspacing=0.65, handletextpad=0.3)
fig.tight_layout(pad=0.25, rect=(0, 0, 1, 0.88), w_pad=0.65)
fig.savefig(HERE / "usecases.pdf")
print("figures written")
