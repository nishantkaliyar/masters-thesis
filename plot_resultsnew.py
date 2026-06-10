"""
Scientific-quality plots for IoV DQN routing comparison.
Figures:
  fig1 — PDR  bar: 2×2 subplots, one panel per selfish ratio, x=protocol
  fig2 — Delay bar: same layout
  fig3 — PDR  line: degradation curves, one line per protocol
  fig4 — Delay line: same
  fig5 — DQN learning curve at all 4 selfish ratios on one graph
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtk
from matplotlib.patches import Patch

# ── load data ─────────────────────────────────────────────────
with open("compare_results.json") as f: raw   = json.load(f)
with open("extra_data.json")       as f: extra = json.load(f)

RATIOS    = [0.10, 0.30, 0.50, 0.70]
RLABELS   = ["10%", "30%", "50%", "70%"]
PROTOCOLS = ["Greedy", "RBI", "FCIM", "BTM", "RP-IoV", "DQN"]

pdr   = {p: [raw.get(f"{p}|{r}", [0,0])[0] for r in RATIOS] for p in PROTOCOLS}
delay = {p: [raw.get(f"{p}|{r}", [0,0])[1] for r in RATIOS] for p in PROTOCOLS}

# ── global style ─────────────────────────────────────────────
matplotlib.rcParams.update({
    "font.family":       "serif",
    "font.serif":        ["Times New Roman", "DejaVu Serif"],
    "mathtext.fontset":  "stix",
    "font.size":         9,
    "axes.titlesize":    9,
    "axes.labelsize":    9,
    "xtick.labelsize":   8,
    "ytick.labelsize":   8,
    "legend.fontsize":   8,
    "legend.framealpha": 0.85,
    "legend.edgecolor":  "0.7",
    "axes.linewidth":    0.8,
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.grid":         True,
    "grid.linewidth":    0.5,
    "grid.linestyle":    "--",
    "grid.alpha":        0.35,
    "lines.linewidth":   1.6,
    "lines.markersize":  5,
    "patch.linewidth":   0.5,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "savefig.dpi":       300,
    "savefig.bbox":      "tight",
    "savefig.pad_inches":0.05,
})

OUT = "resultsnew"
os.makedirs(OUT, exist_ok=True)

# ── palettes ──────────────────────────────────────────────────
PCOL = {            # per-protocol (Wong 2011 colorblind-safe)
    "Greedy": "#808080",
    "RBI":    "#E69F00",
    "FCIM":   "#56B4E9",
    "BTM":    "#009E73",
    "RP-IoV": "#0072B2",
    "DQN":    "#D55E00",
}
PMARK = {"Greedy":"o","RBI":"s","FCIM":"^","BTM":"D","RP-IoV":"P","DQN":"*"}
PLINE = {"Greedy":"--","RBI":"-.","FCIM":":","BTM":"--","RP-IoV":"-.","DQN":"-"}

RCOL  = ["#2ca02c","#ff7f0e","#d62728","#7f0000"]  # ratio: green→dark-red

xp    = np.arange(len(PROTOCOLS))
XR    = [10, 30, 50, 70]

def save(fig, name):
    path = f"{OUT}/{name}"
    fig.savefig(path)
    plt.close(fig)
    print(f"Saved: {path}")


# ════════════════════════════════════════════════════════════════
# FIG 1 — PDR bars: 2×2, one panel per selfish ratio
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.2),
                         sharey=True, sharex=False)
axes = axes.flatten()

for idx, (ratio, rlabel) in enumerate(zip(RATIOS, RLABELS)):
    ax  = axes[idx]
    ri  = RATIOS.index(ratio)
    vals = [pdr[p][ri] for p in PROTOCOLS]
    bars = ax.bar(xp, vals, width=0.55,
                  color=[PCOL[p] for p in PROTOCOLS],
                  edgecolor="white", linewidth=0.5)

    # value labels on bars
    for bar, v in zip(bars, vals):
        if v >= 3:
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + 0.8,
                    f"{v:.1f}", ha="center", va="bottom",
                    fontsize=6.5, color="0.25")

    ax.set_title(f"Selfish Ratio = {rlabel}", pad=4)
    ax.set_xticks(xp)
    ax.set_xticklabels(PROTOCOLS, rotation=20, ha="right")
    ax.set_ylim(0, 75)
    ax.yaxis.set_major_formatter(mtk.FormatStrFormatter("%.0f%%"))
    ax.yaxis.set_minor_locator(mtk.MultipleLocator(5))
    ax.set_axisbelow(True)
    if idx % 2 == 0:
        ax.set_ylabel("PDR (%)")

legend_handles = [Patch(facecolor=PCOL[p], edgecolor="0.6", label=p)
                  for p in PROTOCOLS]
fig.legend(handles=legend_handles, loc="lower center",
           ncol=6, framealpha=0.9, handlelength=1.2,
           bbox_to_anchor=(0.5, -0.02))
fig.suptitle("Packet Delivery Ratio — All Protocols at Each Selfish Node Ratio",
             fontsize=10, y=1.01)
fig.tight_layout()
save(fig, "fig1_pdr_bar.png")


# ════════════════════════════════════════════════════════════════
# FIG 2 — Delay bars: 2×2, one panel per selfish ratio
# ════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(7.0, 5.2),
                         sharey=True, sharex=False)
axes = axes.flatten()

for idx, (ratio, rlabel) in enumerate(zip(RATIOS, RLABELS)):
    ax  = axes[idx]
    ri  = RATIOS.index(ratio)
    vals = [delay[p][ri] for p in PROTOCOLS]
    bars = ax.bar(xp, vals, width=0.55,
                  color=[PCOL[p] for p in PROTOCOLS],
                  edgecolor="white", linewidth=0.5)

    for bar, v in zip(bars, vals):
        if v >= 0.5:
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + 0.15,
                    f"{v:.1f}", ha="center", va="bottom",
                    fontsize=6.5, color="0.25")

    ax.set_title(f"Selfish Ratio = {rlabel}", pad=4)
    ax.set_xticks(xp)
    ax.set_xticklabels(PROTOCOLS, rotation=20, ha="right")
    ax.set_ylim(0, 14)
    ax.yaxis.set_minor_locator(mtk.MultipleLocator(1))
    ax.set_axisbelow(True)
    if idx % 2 == 0:
        ax.set_ylabel("Avg Delay (s)")

fig.legend(handles=legend_handles, loc="lower center",
           ncol=6, framealpha=0.9, handlelength=1.2,
           bbox_to_anchor=(0.5, -0.02))
fig.suptitle("Average Delivery Delay — All Protocols at Each Selfish Node Ratio",
             fontsize=10, y=1.01)
fig.tight_layout()
save(fig, "fig2_delay_bar.png")


# ════════════════════════════════════════════════════════════════
# FIG 3 — PDR line: degradation curves
# ════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(5.5, 3.4))
for p in PROTOCOLS:
    lw = 2.0 if p == "DQN" else 1.5
    ms = 7  if p == "DQN" else 5
    ax.plot(XR, pdr[p], color=PCOL[p], marker=PMARK[p],
            linestyle=PLINE[p], label=p, linewidth=lw, markersize=ms,
            zorder=3 if p == "DQN" else 2)

ax.set_xlabel("Selfish Node Ratio (%)")
ax.set_ylabel("Packet Delivery Ratio (%)")
ax.set_title("PDR Degradation Under Increasing Selfish Node Ratio")
ax.set_xticks(XR); ax.set_xticklabels(RLABELS)
ax.set_xlim(5, 75); ax.set_ylim(0, 75)
ax.yaxis.set_major_formatter(mtk.FormatStrFormatter("%.0f%%"))
ax.yaxis.set_minor_locator(mtk.MultipleLocator(5))
ax.set_axisbelow(True)
ax.legend(loc="upper right", ncol=2, handlelength=1.8)
fig.tight_layout()
save(fig, "fig3_pdr_line.png")


# ════════════════════════════════════════════════════════════════
# FIG 4 — Delay line
# ════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(5.5, 3.4))
for p in PROTOCOLS:
    lw = 2.0 if p == "DQN" else 1.5
    ms = 7  if p == "DQN" else 5
    ax.plot(XR, delay[p], color=PCOL[p], marker=PMARK[p],
            linestyle=PLINE[p], label=p, linewidth=lw, markersize=ms,
            zorder=3 if p == "DQN" else 2)

ax.set_xlabel("Selfish Node Ratio (%)")
ax.set_ylabel("Average Delivery Delay (s)")
ax.set_title("Average Delay Under Increasing Selfish Node Ratio")
ax.set_xticks(XR); ax.set_xticklabels(RLABELS)
ax.set_xlim(5, 75); ax.set_ylim(0, 14)
ax.yaxis.set_minor_locator(mtk.MultipleLocator(1))
ax.set_axisbelow(True)
ax.legend(loc="upper right", ncol=2, handlelength=1.8)
fig.tight_layout()
save(fig, "fig4_delay_line.png")


# ════════════════════════════════════════════════════════════════
# FIG 5 — DQN learning curve + epsilon decay, all 4 selfish ratios
#          Top panel : PDR per run
#          Bottom panel: Epsilon per run
# ════════════════════════════════════════════════════════════════
lc_all = extra.get("dqn_learning_all_ratios", {})
runs   = list(range(1, 6))

fig, (ax_pdr, ax_eps) = plt.subplots(
    2, 1, figsize=(5.5, 5.0),
    sharex=True,
    gridspec_kw={"height_ratios": [1.6, 1], "hspace": 0.08}
)

for ratio, rc, rlabel in zip(RATIOS, RCOL, RLABELS):
    curve = lc_all.get(str(ratio), {})
    pdrs  = curve.get("pdrs",     [])
    eps   = curve.get("epsilons", [])
    if not pdrs:
        continue
    r_runs = list(range(1, len(pdrs) + 1))

    # ── PDR panel ──
    ax_pdr.plot(r_runs, pdrs, color=rc, marker="o",
                linewidth=1.8, markersize=5,
                label=f"Selfish = {rlabel}")

    # ── Epsilon panel ──
    if eps:
        e_runs = list(range(1, len(eps) + 1))
        ax_eps.plot(e_runs, eps, color=rc, marker="s",
                    linestyle="--", linewidth=1.4, markersize=4)

# PDR panel styling
ax_pdr.set_ylabel("Packet Delivery Ratio (%)")
ax_pdr.set_title("DQN Learning Convergence and Exploration Decay\n"
                 "Across All Selfish Node Ratios")
ax_pdr.set_ylim(0, 80)
ax_pdr.yaxis.set_major_formatter(mtk.FormatStrFormatter("%.0f%%"))
ax_pdr.yaxis.set_minor_locator(mtk.MultipleLocator(5))
ax_pdr.set_axisbelow(True)
ax_pdr.legend(loc="lower right", handlelength=1.8, fontsize=8)

# Epsilon panel styling
ax_eps.set_xlabel("Training Run")
ax_eps.set_ylabel("Exploration Rate ε")
ax_eps.set_ylim(-0.05, 1.1)
ax_eps.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
ax_eps.yaxis.set_major_formatter(mtk.FormatStrFormatter("%.2f"))
ax_eps.axhline(0.01, color="0.5", linestyle=":", linewidth=1.0,
               label="ε min = 0.01")
ax_eps.set_axisbelow(True)
ax_eps.legend(loc="upper right", handlelength=1.8, fontsize=8)

# Shared x-axis
ax_eps.set_xticks(runs)
ax_eps.set_xlim(0.7, 5.3)

fig.tight_layout()
save(fig, "fig5_dqn_learning.png")

# clean up old fig5/fig6 if present
for old in ("fig5_selfish_drops.png", "fig6_dqn_learning.png"):
    p = f"{OUT}/{old}"
    if os.path.exists(p):
        os.remove(p)
        print(f"Removed: {p}")

print(f"\nAll figures saved to ./{OUT}/")
