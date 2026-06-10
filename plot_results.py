import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ── data ──────────────────────────────────────────────────────
with open("compare_results.json") as f:
    raw = json.load(f)

RATIOS    = [0.10, 0.30, 0.50, 0.70]
PROTOCOLS = ["Greedy", "RBI", "FCIM", "BTM", "RP-IoV", "DQN"]
X_LABELS  = ["10%", "30%", "50%", "70%"]
X         = np.array([10, 30, 50, 70])

pdr   = {p: [raw.get(f"{p}|{r}", [0, 0])[0] for r in RATIOS] for p in PROTOCOLS}
delay = {p: [raw.get(f"{p}|{r}", [0, 0])[1] for r in RATIOS] for p in PROTOCOLS}

# ── style ─────────────────────────────────────────────────────
COLORS = {
    "Greedy": "#6c757d",
    "RBI":    "#e67e22",
    "FCIM":   "#3498db",
    "BTM":    "#9b59b6",
    "RP-IoV": "#27ae60",
    "DQN":    "#e74c3c",
}
MARKERS = {
    "Greedy": "o",
    "RBI":    "s",
    "FCIM":   "^",
    "BTM":    "D",
    "RP-IoV": "P",
    "DQN":    "*",
}
LINESTYLES = {p: "--" for p in PROTOCOLS}
LINESTYLES["RP-IoV"] = "-."
LINESTYLES["DQN"]    = "-"

OUT = "results"
os.makedirs(OUT, exist_ok=True)

plt.rcParams.update({
    "font.family":    "DejaVu Sans",
    "font.size":      11,
    "axes.titlesize": 13,
    "axes.labelsize": 12,
    "legend.fontsize": 9.5,
    "lines.linewidth": 2.2,
    "lines.markersize": 7,
})


# ══════════════════════════════════════════════════════════════
# 1. PDR vs Selfish Ratio — line plot
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5))
for p in PROTOCOLS:
    ms = 10 if p == "DQN" else 7
    ax.plot(X, pdr[p], color=COLORS[p], marker=MARKERS[p],
            linestyle=LINESTYLES[p], label=p, markersize=ms)

ax.set_xlabel("Selfish Node Ratio")
ax.set_ylabel("Packet Delivery Ratio (%)")
ax.set_title("PDR vs Selfish Node Ratio")
ax.set_xticks(X); ax.set_xticklabels(X_LABELS)
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.set_ylim(0, 75)
ax.legend(loc="upper right", framealpha=0.9)
ax.grid(True, linestyle=":", alpha=0.5)
fig.tight_layout()
fig.savefig(f"{OUT}/pdr_vs_selfish.png", dpi=150)
plt.close(fig)
print("Saved: pdr_vs_selfish.png")


# ══════════════════════════════════════════════════════════════
# 2. Avg Delay vs Selfish Ratio — line plot
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5))
for p in PROTOCOLS:
    ms = 10 if p == "DQN" else 7
    ax.plot(X, delay[p], color=COLORS[p], marker=MARKERS[p],
            linestyle=LINESTYLES[p], label=p, markersize=ms)

ax.set_xlabel("Selfish Node Ratio")
ax.set_ylabel("Average Delivery Delay (s)")
ax.set_title("Average Delay vs Selfish Node Ratio")
ax.set_xticks(X); ax.set_xticklabels(X_LABELS)
ax.set_ylim(0, 15)
ax.legend(loc="upper right", framealpha=0.9)
ax.grid(True, linestyle=":", alpha=0.5)
fig.tight_layout()
fig.savefig(f"{OUT}/delay_vs_selfish.png", dpi=150)
plt.close(fig)
print("Saved: delay_vs_selfish.png")


# ══════════════════════════════════════════════════════════════
# 3. PDR grouped bar chart
# ══════════════════════════════════════════════════════════════
n_proto = len(PROTOCOLS)
n_ratio = len(RATIOS)
bar_w   = 0.12
offsets = np.linspace(-(n_proto - 1) / 2 * bar_w,
                       (n_proto - 1) / 2 * bar_w, n_proto)

fig, ax = plt.subplots(figsize=(10, 5.5))
for i, p in enumerate(PROTOCOLS):
    ax.bar(X + offsets[i], pdr[p], width=bar_w,
           color=COLORS[p], label=p, edgecolor="white", linewidth=0.4)

ax.set_xlabel("Selfish Node Ratio")
ax.set_ylabel("Packet Delivery Ratio (%)")
ax.set_title("PDR Comparison — All Protocols × Selfish Ratios")
ax.set_xticks(X); ax.set_xticklabels(X_LABELS)
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.set_ylim(0, 75)
ax.legend(loc="upper right", framealpha=0.9, ncol=2)
ax.grid(True, axis="y", linestyle=":", alpha=0.5)
fig.tight_layout()
fig.savefig(f"{OUT}/pdr_bar_grouped.png", dpi=150)
plt.close(fig)
print("Saved: pdr_bar_grouped.png")


# ══════════════════════════════════════════════════════════════
# 4. Delay grouped bar chart
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 5.5))
for i, p in enumerate(PROTOCOLS):
    ax.bar(X + offsets[i], delay[p], width=bar_w,
           color=COLORS[p], label=p, edgecolor="white", linewidth=0.4)

ax.set_xlabel("Selfish Node Ratio")
ax.set_ylabel("Average Delivery Delay (s)")
ax.set_title("Delay Comparison — All Protocols × Selfish Ratios")
ax.set_xticks(X); ax.set_xticklabels(X_LABELS)
ax.set_ylim(0, 15)
ax.legend(loc="upper right", framealpha=0.9, ncol=2)
ax.grid(True, axis="y", linestyle=":", alpha=0.5)
fig.tight_layout()
fig.savefig(f"{OUT}/delay_bar_grouped.png", dpi=150)
plt.close(fig)
print("Saved: delay_bar_grouped.png")


# ══════════════════════════════════════════════════════════════
# 5. PDR heatmap (protocols × selfish ratios)
# ══════════════════════════════════════════════════════════════
matrix = np.array([[pdr[p][i] for i in range(n_ratio)] for p in PROTOCOLS])

fig, ax = plt.subplots(figsize=(7, 4.5))
im = ax.imshow(matrix, aspect="auto", cmap="RdYlGn", vmin=0, vmax=70)
plt.colorbar(im, ax=ax, label="PDR (%)")

ax.set_xticks(range(n_ratio)); ax.set_xticklabels(X_LABELS)
ax.set_yticks(range(n_proto)); ax.set_yticklabels(PROTOCOLS)
ax.set_xlabel("Selfish Node Ratio")
ax.set_title("PDR Heatmap — Protocol × Selfish Ratio")

for i in range(n_proto):
    for j in range(n_ratio):
        val = matrix[i, j]
        color = "white" if val < 20 else "black"
        ax.text(j, i, f"{val:.1f}%", ha="center", va="center",
                fontsize=9, color=color, fontweight="bold")

fig.tight_layout()
fig.savefig(f"{OUT}/pdr_heatmap.png", dpi=150)
plt.close(fig)
print("Saved: pdr_heatmap.png")


# ══════════════════════════════════════════════════════════════
# 6. PDR degradation — normalised drop from 10% baseline
# ══════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5))
for p in PROTOCOLS:
    base = pdr[p][0] if pdr[p][0] > 0 else 1
    norm = [v / base * 100 for v in pdr[p]]
    ms = 10 if p == "DQN" else 7
    ax.plot(X, norm, color=COLORS[p], marker=MARKERS[p],
            linestyle=LINESTYLES[p], label=p, markersize=ms)

ax.axhline(50, color="gray", linestyle=":", linewidth=1, label="50% retention")
ax.set_xlabel("Selfish Node Ratio")
ax.set_ylabel("PDR retained vs 10% baseline (%)")
ax.set_title("PDR Resilience — Normalised Drop Under Increasing Selfishness")
ax.set_xticks(X); ax.set_xticklabels(X_LABELS)
ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax.set_ylim(0, 115)
ax.legend(loc="upper right", framealpha=0.9)
ax.grid(True, linestyle=":", alpha=0.5)
fig.tight_layout()
fig.savefig(f"{OUT}/pdr_resilience.png", dpi=150)
plt.close(fig)
print("Saved: pdr_resilience.png")


# ══════════════════════════════════════════════════════════════
# 7. DQN vs best baseline (RP-IoV) — dual-axis PDR + Delay
# ══════════════════════════════════════════════════════════════
fig, ax1 = plt.subplots(figsize=(8, 5))
ax2 = ax1.twinx()

for p, ls in [("RP-IoV", "-."), ("DQN", "-")]:
    ax1.plot(X, pdr[p], color=COLORS[p], marker=MARKERS[p],
             linestyle=ls, label=f"{p} PDR", linewidth=2.2,
             markersize=8 if p == "DQN" else 7)
    ax2.plot(X, delay[p], color=COLORS[p], marker=MARKERS[p],
             linestyle=":", label=f"{p} Delay", linewidth=1.5,
             markersize=8 if p == "DQN" else 7, alpha=0.7)

ax1.set_xlabel("Selfish Node Ratio")
ax1.set_ylabel("PDR (%)", color="black")
ax2.set_ylabel("Avg Delay (s)", color="gray")
ax1.set_title("DQN vs RP-IoV — PDR and Delay")
ax1.set_xticks(X); ax1.set_xticklabels(X_LABELS)
ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
ax1.set_ylim(0, 75); ax2.set_ylim(0, 20)
ax2.tick_params(axis="y", labelcolor="gray")

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", framealpha=0.9)
ax1.grid(True, linestyle=":", alpha=0.4)
fig.tight_layout()
fig.savefig(f"{OUT}/dqn_vs_rpiov.png", dpi=150)
plt.close(fig)
print("Saved: dqn_vs_rpiov.png")

print(f"\nAll 7 plots saved to ./{OUT}/")
