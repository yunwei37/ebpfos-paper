"""Evaluation figures from the numbers stated in the paper; python3 figures/evalfigs.py writes coverage.pdf, fastpath.pdf, switching.pdf and usecases.pdf."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, GREEN, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a8986"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42, "hatch.linewidth": 0.5})


def tidy(ax, grid="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="both", length=2, width=0.5)
    if grid == "y":
        ax.yaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)
    else:
        ax.xaxis.grid(True, color="#e4e3df", linewidth=0.5, zorder=0)


# Coverage: verified and trusted definitions per configuration, with the live replaceable count
CONF = ["minimal", "network", "file systems", "isolation"]
VERIFIED = [15540, 18794, 20539, 20980]
TRUSTED = [6676, 8072, 10198, 10711]
LIVE = [20117, 24327, 28132, 29094]
SHARE = ["69.9%", "70.0%", "66.8%", "66.2%"]
fig, ax = plt.subplots(figsize=(3.33, 1.36))
ys = list(range(len(CONF)))[::-1]
ax.barh(ys, [v / 1000 for v in VERIFIED], color=BLUE, height=0.6, label="verified", zorder=2)
ax.barh(ys, [t / 1000 for t in TRUSTED], left=[v / 1000 for v in VERIFIED], color=GREEN, height=0.6,
        label="trusted, running as eBPF", zorder=2)
ax.scatter([l / 1000 for l in LIVE], ys, marker="|", s=140, color="black", linewidths=1.2,
           label="replaceable while running", zorder=3)
for y, v, s in zip(ys, VERIFIED, SHARE):
    ax.text(v / 2000, y, s, ha="center", va="center", color="white", fontsize=7, zorder=4)
ax.set_yticks(ys, CONF)
ax.set_xlabel("C function definitions (thousands)")
ax.set_xlim(0, 33)
tidy(ax, grid="x")
ax.legend(loc="lower center", ncol=3, frameon=False, fontsize=7, bbox_to_anchor=(0.45, 1.0),
          handlelength=1.0, columnspacing=0.8, handletextpad=0.3)
fig.tight_layout()
fig.savefig(HERE / "coverage.pdf")

# Fast paths: median paired throughput ratio over Native, trusted and verified versions
SVC = ["BIND", "Unbound", "Apache", "Memcached\nGET", "Redis\nGET"]
TR = [11.1, 8.0, 7.2, 2.2, 2.4]
VE = [14.0, 11.6, 11.0, 2.9, 2.5]
fig, ax = plt.subplots(figsize=(3.33, 1.38))
xs = range(len(SVC))
w = 0.38
ax.bar([x - w / 2 for x in xs], TR, width=w, color=GREEN, label="trusted", zorder=2)
ax.bar([x + w / 2 for x in xs], VE, width=w, color=BLUE, label="verified", zorder=2)
for x, v in zip(xs, VE):
    ax.text(x + w / 2, v + 0.3, f"{v:.1f}$\\times$", ha="center", va="bottom", fontsize=7)
ax.axhline(1.0, color="#52514e", linewidth=0.6, linestyle=(0, (3, 2)), zorder=3)
ax.set_xticks(list(xs), SVC)
ax.set_ylabel("throughput over native")
ax.set_ylim(0, 16)
tidy(ax)
ax.legend(loc="upper right", frameon=False, fontsize=7, handlelength=1.0)
fig.tight_layout()
fig.savefig(HERE / "fastpath.pdf")

# Switching the fair class under load: p99 latency within 100 ms of a switch against a Native run
APP = ["PostgreSQL", "nginx", "Redis SET"]
NEAR = [218, 8.6, 34.2]
NAT = [281, 12.9, 57.1]
fig, axes = plt.subplots(1, 3, figsize=(3.33, 1.28))
for ax, a, n, s in zip(axes, APP, NAT, NEAR):
    ax.bar([0], [n], width=0.6, color=GRAY, label="native baseline", zorder=2)
    ax.bar([1], [s], width=0.6, color=BLUE, label="within 100 ms of a switch", zorder=2)
    ax.set_xticks([])
    ax.set_title(a, fontsize=8, pad=2)
    tidy(ax)
axes[0].set_ylabel("p99 latency (ms)")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.02),
           handlelength=1.0, columnspacing=0.8)
fig.tight_layout(rect=(0, 0.1, 1, 1), w_pad=0.6)
fig.savefig(HERE / "switching.pdf")

# Use cases: wakeup versions for one service, and agent workspaces against OverlayFS
fig, (a1, a2) = plt.subplots(1, 2, figsize=(3.33, 1.6), gridspec_kw={"width_ratios": [1.75, 1]})
WK = ["PostgreSQL", "Redis\nSET", "Redis\nGET", "nginx"]
GAIN = [15.6, 478, 91.3, 37.4]
a1.bar(range(4), GAIN, color=[BLUE, ORANGE, ORANGE, GREEN], width=0.6, zorder=2)
for x, g in enumerate(GAIN):
    a1.text(x, g * 1.15, f"+{g:g}%", ha="center", va="bottom", fontsize=7)
a1.set_yscale("log")
a1.set_xlim(-0.55, 3.55)
a1.set_ylim(5, 2000)
a1.set_xticks(range(4), WK, fontsize=6)
a1.set_ylabel("gain (%)")
a1.set_title("(a) versions of wakeup code", fontsize=8, loc="left", pad=2)
tidy(a1)
a2.bar([0, 1], [25.940, 46.165], color=[GRAY, BLUE], width=0.6, zorder=2)
a2.set_xticks([0, 1], ["OverlayFS", "agent's\nversion"], fontsize=6.5)
a2.set_ylabel("thousand workspaces\nper second")
a2.set_title("(b) workspaces", fontsize=8, loc="left", pad=2)
tidy(a2)
fig.tight_layout(w_pad=1.2)
fig.savefig(HERE / "usecases.pdf")
print("figures written")
