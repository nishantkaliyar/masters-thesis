"""Generate supporting schematic diagrams for the thesis (Figures/)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Rectangle
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 12,
})

OUT = "thesis/Figures/"

WONG = {
    "blue": "#0072B2", "vermillion": "#D55E00", "green": "#009E73",
    "orange": "#E69F00", "sky": "#56B4E9", "yellow": "#F0E442",
    "purple": "#CC79A7", "grey": "#999999", "black": "#000000",
}


def box(ax, xy, w, h, text, fc="#FFFFFF", ec="#000000", fs=11, lw=1.4, style="round,pad=0.02"):
    x, y = xy
    p = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=lw, mutation_scale=12)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, wrap=True)
    return (x + w / 2, y + h / 2)


def arrow(ax, p0, p1, color="#000000", lw=1.6, style="-|>", rad=0.0, ls="-"):
    a = FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=16,
                        color=color, lw=lw, connectionstyle=f"arc3,rad={rad}", linestyle=ls)
    ax.add_patch(a)


# ----------------------------------------------------------------------
# Fig: IoV / VANET communication architecture (V2V, V2I, V2N)
# ----------------------------------------------------------------------
def fig_iov_architecture():
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis("off")

    # Cloud / network layer
    box(ax, (4.2, 6.6), 3.6, 1.0, "Cloud / Edge Servers\n(V2N — Internet of Vehicles)",
        fc=WONG["sky"], fs=11)
    # RSU infrastructure
    box(ax, (0.4, 3.7), 2.4, 0.9, "Roadside Unit\n(RSU)", fc=WONG["yellow"], fs=10)
    box(ax, (9.0, 3.7), 2.4, 0.9, "Roadside Unit\n(RSU)", fc=WONG["yellow"], fs=10)

    # Vehicles
    vpos = [(3.0, 1.2), (5.2, 1.2), (7.4, 1.2), (4.1, 2.7), (6.3, 2.7)]
    for i, (x, y) in enumerate(vpos):
        box(ax, (x, y), 1.3, 0.7, f"V{i+1}", fc=WONG["green"], fs=10)

    centers = [(x + 0.65, y + 0.35) for (x, y) in vpos]

    # V2V links
    v2v = [(0, 1), (1, 2), (0, 3), (3, 4), (1, 4), (4, 2)]
    for a, b in v2v:
        arrow(ax, centers[a], centers[b], color=WONG["vermillion"], lw=1.4, style="<|-|>", rad=0.12)

    # V2I links
    arrow(ax, centers[0], (1.6, 3.7), color=WONG["blue"], lw=1.5, style="<|-|>")
    arrow(ax, centers[2], (10.2, 3.7), color=WONG["blue"], lw=1.5, style="<|-|>")
    # RSU to cloud
    arrow(ax, (1.6, 4.6), (4.6, 6.6), color=WONG["black"], lw=1.4, style="-|>", rad=-0.15)
    arrow(ax, (10.2, 4.6), (7.4, 6.6), color=WONG["black"], lw=1.4, style="-|>", rad=0.15)

    # Legend
    ax.plot([], [], color=WONG["vermillion"], lw=2, label="V2V (vehicle-to-vehicle)")
    ax.plot([], [], color=WONG["blue"], lw=2, label="V2I (vehicle-to-infrastructure)")
    ax.plot([], [], color=WONG["black"], lw=2, label="V2N (vehicle-to-network)")
    ax.legend(loc="lower center", ncol=3, frameon=False, fontsize=9.5, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout()
    fig.savefig(OUT + "fig_iov_architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: Agent-environment reinforcement learning loop
# ----------------------------------------------------------------------
def fig_rl_loop():
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.set_xlim(0, 12); ax.set_ylim(0, 6); ax.axis("off")

    box(ax, (1.0, 3.6), 3.4, 1.4, "Agent\n(DQN Routing Policy)", fc=WONG["vermillion"], fs=12)
    box(ax, (7.6, 3.6), 3.4, 1.4, "Environment\n(SUMO + TraCI VANET)", fc=WONG["blue"], fs=12)

    # action arrow (top)
    arrow(ax, (4.4, 4.6), (7.6, 4.6), color=WONG["black"], lw=1.8)
    ax.text(6.0, 4.85, r"Action $a_t$ (Greedy / Trust / Escape)", ha="center", fontsize=10)

    # state + reward arrows (bottom)
    arrow(ax, (7.6, 4.0), (4.4, 4.0), color=WONG["green"], lw=1.8, rad=0.0)
    ax.text(6.0, 3.35, r"State $s_{t+1}$,  Reward $r_{t+1}$", ha="center", fontsize=10, color=WONG["green"])

    # State description
    box(ax, (7.4, 1.0), 3.8, 1.6,
        r"$s = [\,d_{dest},\ n_{willing},\ \bar{\tau}\,]$"
        "\nState vector observed\nat each forwarding node", fc="#F4F4F4", fs=10)
    arrow(ax, (9.3, 3.6), (9.3, 2.6), color=WONG["grey"], lw=1.3, ls="--")

    box(ax, (0.8, 1.0), 3.8, 1.6,
        r"Replay buffer $\mathcal{D}$, target net,"
        "\n" r"$\epsilon$-greedy, Bellman update", fc="#F4F4F4", fs=10)
    arrow(ax, (2.7, 3.6), (2.7, 2.6), color=WONG["grey"], lw=1.3, ls="--")

    fig.tight_layout()
    fig.savefig(OUT + "fig_rl_loop.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: 5x5 grid network with communication range disc
# ----------------------------------------------------------------------
def fig_grid_network():
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    ax.set_xlim(-60, 860); ax.set_ylim(-60, 860); ax.set_aspect("equal")

    # grid roads (5x5 -> lines at 0,200,400,600,800)
    ticks = [0, 200, 400, 600, 800]
    for t in ticks:
        ax.plot([t, t], [0, 800], color=WONG["grey"], lw=6, alpha=0.35, solid_capstyle="round")
        ax.plot([0, 800], [t, t], color=WONG["grey"], lw=6, alpha=0.35, solid_capstyle="round")

    rng = np.random.default_rng(7)
    # place vehicles roughly on roads
    pts = []
    for _ in range(34):
        if rng.random() < 0.5:
            x = rng.choice(ticks); y = rng.uniform(0, 800)
        else:
            x = rng.uniform(0, 800); y = rng.choice(ticks)
        pts.append((x, y))
    pts = np.array(pts)

    selfish = rng.random(len(pts)) < 0.30
    ax.scatter(pts[~selfish, 0], pts[~selfish, 1], s=55, c=WONG["green"],
               edgecolors="k", lw=0.6, zorder=4, label="Cooperative vehicle")
    ax.scatter(pts[selfish, 0], pts[selfish, 1], s=70, c=WONG["vermillion"],
               marker="X", edgecolors="k", lw=0.6, zorder=4, label="Selfish vehicle")

    # communication range disc around one node
    src = pts[3]
    disc = Circle((src[0], src[1]), 150, fc=WONG["blue"], ec=WONG["blue"], alpha=0.12, lw=1.5, zorder=2)
    ax.add_patch(disc)
    ax.scatter([src[0]], [src[1]], s=120, c=WONG["blue"], edgecolors="k", lw=1.0, zorder=5, marker="s")
    ax.annotate("150 m\ncomm. range", (src[0] + 110, src[1] + 110), fontsize=9.5, color=WONG["blue"])

    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    ax.set_title("5$\\times$5 Manhattan Grid (800 m $\\times$ 800 m)", fontsize=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=False, fontsize=9)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT + "fig_grid_network.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: DQN multilayer perceptron architecture (3-24-24-3)
# ----------------------------------------------------------------------
def fig_dqn_arch():
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis("off")

    layers = [3, 6, 6, 3]           # 6 drawn neurons stand in for 24
    labels = ["Input\n(state, 3)", "Hidden 1\nReLU (24)", "Hidden 2\nReLU (24)", "Output\nQ-values (3)"]
    xs = [1.5, 4.5, 7.5, 10.5]
    colors = [WONG["green"], WONG["sky"], WONG["sky"], WONG["vermillion"]]
    coords = []
    for li, (n, x, c) in enumerate(zip(layers, xs, colors)):
        ys = np.linspace(1.4, 6.6, n)
        layer_coords = []
        for y in ys:
            circ = Circle((x, y), 0.28, fc=c, ec="k", lw=1.0, zorder=3)
            ax.add_patch(circ)
            layer_coords.append((x, y))
        coords.append(layer_coords)
        ax.text(x, 7.4, labels[li], ha="center", fontsize=10.5)

    # connections
    for li in range(len(coords) - 1):
        for (x0, y0) in coords[li]:
            for (x1, y1) in coords[li + 1]:
                ax.plot([x0, x1], [y0, y1], color=WONG["grey"], lw=0.4, alpha=0.5, zorder=1)

    # action labels at output
    act = ["Greedy", "Trust", "Escape"]
    for (x, y), a in zip(coords[-1], act):
        ax.text(x + 0.55, y, a, ha="left", va="center", fontsize=9.5)

    # state labels at input
    st = [r"$d_{dest}$", r"$n_{willing}$", r"$\bar{\tau}$"]
    for (x, y), s in zip(coords[0], st):
        ax.text(x - 0.55, y, s, ha="right", va="center", fontsize=10.5)

    fig.tight_layout()
    fig.savefig(OUT + "fig_dqn_arch.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: methodology / simulation workflow
# ----------------------------------------------------------------------
def fig_workflow():
    fig, ax = plt.subplots(figsize=(7.2, 8.8))
    ax.set_xlim(0, 10); ax.set_ylim(0, 14); ax.axis("off")
    steps = [
        ("Generate SUMO grid network\n(netgenerate) + vehicle routes", WONG["sky"]),
        ("Launch SUMO via TraCI;\nassign selfish nodes (prob. p)", WONG["sky"]),
        ("Generate packet:\nrandom source & destination", WONG["yellow"]),
        ("Discover neighbours within 150 m;\nfilter selfish + visited nodes", WONG["yellow"]),
        ("Build state $s_t=[d_{dest}, n_{willing}, \\bar{\\tau}]$", WONG["green"]),
        ("DQN selects action\n(Greedy / Trust / Escape)", WONG["vermillion"]),
        ("Forward packet; compute\nshaped reward $r_t$", WONG["vermillion"]),
        ("Store $(s,a,r,s')$; experience\nreplay + target update", WONG["green"]),
        ("Delivered / TTL / despawn?\nUpdate PDR, delay, hops", WONG["orange"]),
    ]
    y = 12.6; h = 1.05; w = 6.6; x = 1.7
    centers = []
    for txt, c in steps:
        cx, cy = box(ax, (x, y), w, h, txt, fc=c, fs=10)
        centers.append((cx, cy))
        y -= 1.42
    for i in range(len(centers) - 1):
        arrow(ax, (centers[i][0], centers[i][1] - h / 2), (centers[i + 1][0], centers[i + 1][1] + h / 2),
              color="k", lw=1.5)
    # loop back arrow from forward to neighbour discovery
    arrow(ax, (x, centers[6][1]), (x, centers[3][1]), color=WONG["grey"], lw=1.4, rad=0.5, ls="--")
    ax.text(0.5, (centers[3][1] + centers[6][1]) / 2, "next hop", rotation=90,
            va="center", ha="center", fontsize=9, color=WONG["grey"])
    fig.tight_layout()
    fig.savefig(OUT + "fig_workflow.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: taxonomy of selfish-node mitigation schemes
# ----------------------------------------------------------------------
def fig_taxonomy():
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    ax.set_xlim(0, 12); ax.set_ylim(0, 7); ax.axis("off")
    root = box(ax, (4.3, 5.8), 3.4, 0.9, "Selfish-node mitigation\nin VANET / IoV", fc=WONG["sky"], fs=11)
    cats = [
        (0.2, "Reputation /\nTrust (RP-IoV)", WONG["green"]),
        (2.6, "Credit /\nGame theory\n(RBI, FCIM)", WONG["yellow"]),
        (5.6, "Blockchain\n(BTM)", WONG["orange"]),
        (8.7, "Learning-based\n(DQN — proposed)", WONG["vermillion"]),
    ]
    centers = []
    for x, txt, c in cats:
        cx, cy = box(ax, (x, 3.1), 2.6, 1.3, txt, fc=c, fs=10)
        centers.append((cx, cy))
    for cx, cy in centers:
        arrow(ax, (root[0], 5.8), (cx, cy + 0.65), color="k", lw=1.3)
    # leaf notes
    notes = ["Static thresholds,\nslow convergence",
             "Initial-wealth latency,\ncomputational cost",
             "Routing dead zones from\naggressive blacklisting",
             "Adaptive, loop-aware,\nspatial escape"]
    for (cx, cy), n in zip(centers, notes):
        ax.text(cx, 2.4, n, ha="center", va="top", fontsize=8.5, color="#444444")
    fig.tight_layout()
    fig.savefig(OUT + "fig_taxonomy.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------
# Fig: selfish drop counts at 30% (bar)
# ----------------------------------------------------------------------
def fig_selfish_drops():
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    protos = ["Greedy", "RBI", "FCIM", "BTM", "RP-IoV", "DQN"]
    drops = [826, 562, 854, 612, 0, 0]
    cols = [WONG["grey"], WONG["yellow"], WONG["sky"], WONG["green"], WONG["blue"], WONG["vermillion"]]
    bars = ax.bar(protos, drops, color=cols, edgecolor="k", lw=0.8)
    for b, d in zip(bars, drops):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 12, str(d),
                ha="center", fontsize=10)
    ax.set_ylabel("Packets dropped by selfish nodes")
    ax.set_title("Selfish Drops at 30% Selfish Ratio")
    ax.set_ylim(0, 950)
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT + "fig_selfish_drops.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_iov_architecture()
    fig_rl_loop()
    fig_grid_network()
    fig_dqn_arch()
    fig_workflow()
    fig_taxonomy()
    fig_selfish_drops()
    print("All diagrams written to", OUT)
