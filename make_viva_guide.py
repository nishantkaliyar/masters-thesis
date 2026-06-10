"""Generate a Viva Voce preparation study guide PDF for the IoV-DQN thesis."""
import os
import matplotlib
from fpdf import FPDF

FONTDIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
FIG = "thesis/Figures/"

NAVY = (20, 40, 90)
ACCENT = (180, 60, 0)      # vermillion-ish for headings
LIGHT = (235, 238, 245)
GREY = (90, 90, 90)


class Guide(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("DejaVu", "I", 8)
        self.set_text_color(*GREY)
        self.cell(0, 6, "Viva Voce Preparation Guide  —  Adaptive DRL Routing in Selfish IoV Networks",
                  align="C")
        self.ln(8)

    def footer(self):
        if self.page_no() == 1:
            return
        self.set_y(-15)
        self.set_font("DejaVu", "", 8)
        self.set_text_color(*GREY)
        self.cell(0, 8, f"Page {self.page_no()}", align="C")


pdf = Guide()
pdf.set_auto_page_break(auto=True, margin=18)
pdf.set_margins(20, 18, 20)
pdf.add_font("DejaVu", "", os.path.join(FONTDIR, "DejaVuSerif.ttf"))
pdf.add_font("DejaVu", "B", os.path.join(FONTDIR, "DejaVuSerif-Bold.ttf"))
pdf.add_font("DejaVu", "I", os.path.join(FONTDIR, "DejaVuSerif-Italic.ttf"))
pdf.add_font("DejaVu", "BI", os.path.join(FONTDIR, "DejaVuSerif-BoldItalic.ttf"))
pdf.add_font("Sans", "B", os.path.join(FONTDIR, "DejaVuSans-Bold.ttf"))
pdf.add_font("Sans", "", os.path.join(FONTDIR, "DejaVuSans.ttf"))

EPW = pdf.epw  # effective page width


def space(h=3):
    pdf.ln(h)


def cx():
    """Reset cursor x to the left margin (fpdf2 leaves x adrift after centered cells)."""
    pdf.set_x(pdf.l_margin)


def ctext(h, txt, align="C"):
    cx()
    pdf.multi_cell(0, h, txt, align=align)


def h1(text):
    cx()
    if pdf.get_y() > 235:
        pdf.add_page()
    space(2)
    pdf.set_font("Sans", "B", 15)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 8, text)
    pdf.set_draw_color(*ACCENT)
    pdf.set_line_width(0.6)
    y = pdf.get_y() + 1
    pdf.line(pdf.l_margin, y, pdf.l_margin + EPW, y)
    space(4)
    pdf.set_text_color(0, 0, 0)


def h2(text):
    cx()
    if pdf.get_y() > 248:
        pdf.add_page()
    space(2)
    pdf.set_font("Sans", "B", 12)
    pdf.set_text_color(*ACCENT)
    pdf.multi_cell(0, 6.5, text)
    space(1)
    pdf.set_text_color(0, 0, 0)


def body(text, size=11):
    cx()
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 6, text)
    space(1.5)


def bullet(items, size=11):
    pdf.set_font("DejaVu", "", size)
    pdf.set_text_color(0, 0, 0)
    for it in items:
        if pdf.get_y() > 258:
            pdf.add_page()
        cx()
        pdf.set_x(pdf.l_margin + 4)
        pdf.cell(5, 6, "•")
        pdf.multi_cell(EPW - 9, 6, it)
    space(1.5)


def qa(n, q, a):
    cx()
    if pdf.get_y() > 250:
        pdf.add_page()
    pdf.set_font("Sans", "B", 10.5)
    pdf.set_text_color(*NAVY)
    pdf.multi_cell(0, 6, f"Q{n}.  {q}")
    pdf.set_font("DejaVu", "", 10.5)
    pdf.set_text_color(20, 20, 20)
    pdf.set_x(pdf.l_margin + 3)
    pdf.multi_cell(EPW - 3, 5.6, a)
    space(2.5)


def figure(path, w=150, caption=None):
    if pdf.get_y() > 170:
        pdf.add_page()
    x = (pdf.w - w) / 2
    pdf.image(path, x=x, w=w)
    if caption:
        cx()
        pdf.set_font("DejaVu", "I", 9)
        pdf.set_text_color(*GREY)
        pdf.multi_cell(0, 5, caption, align="C")
    pdf.set_text_color(0, 0, 0)
    space(3)


# ============================================================ COVER
pdf.add_page()
pdf.ln(30)
pdf.set_font("Sans", "B", 22)
pdf.set_text_color(*NAVY)
ctext(11, "Viva Voce Preparation Guide")
pdf.ln(4)
pdf.set_draw_color(*ACCENT); pdf.set_line_width(1)
pdf.line(40, pdf.get_y(), pdf.w - 40, pdf.get_y())
pdf.ln(8)
pdf.set_font("DejaVu", "I", 13)
pdf.set_text_color(40, 40, 40)
ctext(7,
    "An Adaptive Deep Reinforcement Learning Framework for Cooperative "
    "Packet Forwarding in Selfish Internet-of-Vehicles Networks")
pdf.ln(10)
pdf.set_font("DejaVu", "", 12)
ctext(7, "Project codename: “The Last Ride”")
pdf.ln(16)
pdf.set_font("DejaVu", "", 11)
pdf.set_text_color(*GREY)
ctext(6.5,
    "A companion study guide for the M.Tech dissertation defence. It explains every "
    "concept the examiners may probe, lists the numbers you must know, and provides "
    "model answers to ~50 anticipated viva questions, including the difficult ones.")
pdf.ln(20)
pdf.set_font("Sans", "B", 11)
pdf.set_text_color(*NAVY)
ctext(6, "Contents")
pdf.set_font("DejaVu", "", 10.5)
pdf.set_text_color(20, 20, 20)
for line in [
    "1. The Thesis in One Page",
    "2. Core Concepts to Learn Cold",
    "3. Results You Must Memorise",
    "4. Viva Questions & Answers (A: Fundamentals, B: Design, C: Results, D: Tough, E: Limitations)",
    "5. Defence Strategies",
    "6. Quick-Reference Sheet (parameters, formulae, glossary)",
]:
    ctext(6, line)

# ============================================================ 1. ONE PAGE
pdf.add_page()
h1("1.  The Thesis in One Page")
body("If you can say the following out loud, fluently, you have the spine of the whole defence:")
body(
    "“Vehicles in the Internet of Vehicles relay each other's data packets hop by hop. "
    "But vehicles are owned by self-interested people, so many behave selfishly: they send and "
    "receive their own traffic but silently drop packets they are asked to forward. As the share "
    "of selfish vehicles rises, packet delivery collapses. Existing defences — reputation "
    "schemes, credit economies, blockchain trust — are good at deciding WHO to trust, but they "
    "still route with a fixed greedy rule, so they get trapped in the dead-ends of city road "
    "geometry. I replaced that fixed rule with a Deep Q-Network agent that LEARNS when to forward "
    "greedily, when to prefer a trusted relay, and when to take an escape step to break out of a "
    "loop. On a SUMO-simulated 5×5 city grid I compared it against five baselines at selfish "
    "ratios from 10% to 70%. My agent delivered the most packets at every level up to 50%, kept a "
    "stable delay where the others' delay collapsed from mass failure, and never forwarded to a "
    "selfish node — demonstrating that adaptive reinforcement learning beats static trust "
    "heuristics for routing in adversarial vehicular networks.”")
h2("The headline result")
bullet([
    "DQN wins PDR at 10% (62.75%), 30% (45.52%), 50% (27.84%); RP-IoV edges ahead only at 70% (15.00% vs 11.94%).",
    "At 30% selfish, DQN delivers ~1.5× the best baseline (RP-IoV 30.22%) and ~2.5× the greedy control (17.87%).",
    "DQN delay is stable (~6.5–7.3 s); baselines' delay FALLS with selfishness — the signature of fast first-hop failure, not efficiency.",
    "DQN and RP-IoV both achieve ZERO selfish drops; the other four leak 560–850 packets to selfish relays at 30%.",
])

# ============================================================ 2. CONCEPTS
pdf.add_page()
h1("2.  Core Concepts to Learn Cold")

h2("2.1  VANET and the Internet of Vehicles (IoV)")
body("A VANET (Vehicular Ad-hoc Network) is a mobile ad-hoc network whose nodes are vehicles. "
     "The IoV is the broader vision that adds roadside units (V2I) and cloud/edge servers (V2N) "
     "to vehicle-to-vehicle links (V2V). The defining difficulty is mobility that is fast but "
     "road-constrained: links last only seconds, and density swings between dense junctions and "
     "empty streets, so the topology is volatile yet structured.")

h2("2.2  The selfish-node problem")
body("Multi-hop delivery assumes every vehicle forwards others' packets. A SELFISH node refuses: "
     "it conserves its battery, bandwidth, and buffer by dropping relay traffic, while still "
     "sending/receiving its own. This is rational self-interest, NOT malice (a malicious node "
     "tries to damage the network; a selfish one just opts out). As the selfish fraction p grows, "
     "cooperative nodes become isolated, multi-hop paths break, and Packet Delivery Ratio crashes.")

h2("2.3  Why existing schemes fall short")
bullet([
    "Reputation/penalty (RP-IoV): scores neighbours and routes around detected selfish nodes — but pairs this with a static greedy rule that gets stuck in local minima (routing loops).",
    "Credit / game theory (RBI, FCIM): reward forwarding, charge for dropping — but suffer 'initial-wealth latency' (selfish nodes spend savings dropping packets first) and per-hop computation cost.",
    "Blockchain (BTM): instant global blacklisting — but so aggressive it fragments the network into sparse 'dead zones' with no trusted neighbour to forward to.",
    "Common flaw: they all decide WHO may forward, then route with a FIXED heuristic. None can change strategy when trapped.",
])
figure(FIG + "fig_taxonomy.png", w=160,
       caption="Figure: families of selfish-node mitigation and each one's characteristic weakness.")

h2("2.4  Reinforcement learning (RL) in plain terms")
body("An AGENT interacts with an ENVIRONMENT in steps. Each step it sees a STATE, picks an ACTION, "
     "and gets a REWARD plus the next state. It learns a POLICY (state → action) that maximises "
     "the total discounted future reward. Here the agent is the forwarding policy and the "
     "environment is the moving vehicular network. RL fits routing because each hop changes the "
     "packet's situation — it is a sequential decision problem.")

h2("2.5  MDP and the Bellman equation")
body("The problem is a Markov Decision Process: ⟨States, Actions, Transitions, Reward, "
     "discount γ⟩. 'Markov' means the next state depends only on the current state and action. "
     "The Bellman optimality equation defines the value of acting optimally:")
body("    Q*(s,a) = E[ r + γ · max_a' Q*(s', a') ]")
body("In words: the value of taking action a in state s equals the immediate reward r plus the "
     "discounted value of behaving optimally from the next state s'. This recursive relationship "
     "is what Q-learning iteratively solves.")

h2("2.6  Q-learning and the Deep Q-Network (DQN)")
body("The Q-value Q(s,a) estimates the expected long-term reward of an action. Tabular Q-learning "
     "stores one value per (state, action) — impossible when the state is continuous. A DQN "
     "approximates Q with a neural network. Three devices make it stable:")
bullet([
    "Experience replay: store past transitions (s, a, r, s', done) in a buffer and train on random minibatches — breaks correlation between consecutive samples.",
    "Target network: a periodically-frozen copy of the network supplies the learning target, so the target doesn't chase the weights being updated.",
    "ε-greedy exploration: act randomly with probability ε (explore), else act greedily (exploit); decay ε over time from 1.0 → 0.01.",
])

h2("2.7  Your design: state, actions, reward")
body("STATE (3 numbers observed at the current carrier):")
bullet([
    "d_dest — distance from the carrier to the destination (how far left to go).",
    "n_willing — number of willing neighbours (not selfish, not already visited): the local opportunity.",
    "τ̄ — average reputation of those willing neighbours: how trustworthy the options are.",
])
body("ACTIONS (each picks a next hop from the willing set):")
bullet([
    "0 – Greedy: neighbour closest to the destination (standard geographic rule).",
    "1 – Trust: neighbour with the highest reputation.",
    "2 – Escape: a random willing neighbour — the key extra freedom to break out of a loop/dead-end.",
])
body("REWARD (shaped to give a dense signal, not just at delivery):")
bullet([
    "Per hop:  r = −1 + 1.5 × (distance closed toward destination).  The −1 discourages aimless hops; the term rewards progress.",
    "+200 on delivery (the dominant goal);  −30 if the hop revisits a node (loop penalty).",
    "−100 on TTL expiry;  −50 on despawn (carrier/destination left the map).",
])

h2("2.8  The five baselines at a glance")
bullet([
    "Greedy (control): pure closest-to-destination, no trust. Establishes the worst case.",
    "RP-IoV: weighted 'node weight' = 0.40·connectivity + 0.30·reputation + 0.20·stability + 0.10·proximity; pre-filters selfish. Strongest baseline.",
    "RBI: game-theoretic score = 0.5·effort(forwarding history) + 0.5·fluke(proximity). Does NOT pre-filter — relies on slow convergence. Weakest.",
    "FCIM: virtual credit economy; selfish node drops while credits>20 (−10 each), forced to cooperate when poor; +5 to forward.",
    "BTM: blockchain trust; start at 100, a single drop = −60 → below 50 → instantly blacklisted network-wide. +10 per good forward.",
])

h2("2.9  Evaluation metrics")
bullet([
    "PDR (Packet Delivery Ratio) = delivered / (generated − despawn losses) × 100%. Despawn (map-edge) losses are excluded as they are not routing failures — this is the 'true PDR'.",
    "Average delay = mean steps from generation to delivery (only over delivered packets).",
    "Selfish drops = packets handed to a selfish relay (measures avoidance).",
    "Average hops = path length of delivered packets.",
])

# ============================================================ 3. RESULTS
pdf.add_page()
h1("3.  Results You Must Memorise")
h2("Packet Delivery Ratio (%) — higher is better")
body("Protocol       10%     30%     50%     70%")
body("Greedy        47.72   17.87    7.21    3.37")
body("RBI           28.48   11.76    6.01    2.44")
body("FCIM          44.31   19.71    7.65    2.90")
body("BTM           57.88   22.70    9.44    2.83")
body("RP-IoV        50.29   30.22   27.14   15.00  ← best baseline; wins only at 70%")
body("DQN (yours)   62.75   45.52   27.84   11.94  ← best at 10/30/50%")
figure(FIG + "fig3_pdr_line.png", w=150,
       caption="Figure: PDR degradation as selfishness rises. DQN dominates until the extreme 70% case.")

h2("Average delay (s) — read WITH the PDR")
body("DQN holds ~7 s across all ratios. Greedy/RBI/FCIM/BTM FALL to ~1–2 s at 70% — because only "
     "trivially short paths survive (mass failure), not because they route well. RP-IoV is highest "
     "(~8–12 s) because connectivity-first routing builds longer but more robust paths.")

h2("Selfish drops at 30%")
body("Greedy 826 | FCIM 854 | BTM 612 | RBI 562 | RP-IoV 0 | DQN 0. "
     "DQN and RP-IoV pre-filter selfish nodes, so they never forward to one.")

h2("Learning convergence")
body("Weights persist across 5 runs, so ε decays 1.0 → 0.13 → 0.01 (by run 3) and keeps falling. "
     "At 10% selfish, PDR climbs 54.4% → 71.7% from run 1 to run 5 — proof the agent improves with "
     "experience rather than by luck.")
figure(FIG + "fig5_dqn_learning.png", w=140,
       caption="Figure: per-run PDR (top) rising as policy matures; ε decay (bottom).")

h2("Overall ordering")
body("DQN  >  RP-IoV  >  BTM  >  FCIM ≈ Greedy  >  RBI")

# ============================================================ 4. Q&A
pdf.add_page()
h1("4.  Viva Questions & Answers")
body("Answer confidently and concisely. If you don't know something, say what you would do to find "
     "out — examiners reward honest reasoning over bluffing.", size=10.5)

h2("Section A — Fundamentals")
A = [
("In one sentence, what problem does your thesis solve?",
 "It keeps packets being delivered in a vehicular network even when a large fraction of vehicles "
 "selfishly refuse to forward, by replacing the usual fixed routing rule with a reinforcement-"
 "learning agent that adapts its forwarding strategy to the situation."),
("What is the difference between a VANET and the IoV?",
 "A VANET is the vehicle-to-vehicle ad-hoc network itself. The IoV is the wider ecosystem that "
 "also includes vehicle-to-infrastructure (roadside units) and vehicle-to-network (cloud/edge) "
 "communication. My work operates at the V2V multi-hop forwarding layer."),
("What exactly is a selfish node, and how is it different from a malicious one?",
 "A selfish node participates as a source and destination but drops packets it is asked to relay, "
 "to conserve its own resources. It is self-interested, not hostile. A malicious node actively "
 "tries to harm the network (e.g. forging or misdirecting traffic). I model selfishness, the more "
 "common and economically rational behaviour."),
("What is reinforcement learning?",
 "A framework where an agent learns by trial and error: it observes a state, takes an action, "
 "receives a reward, and adjusts its policy to maximise long-term reward. No labelled dataset is "
 "needed — the agent generates its own experience by interacting with the environment."),
("What is a Markov Decision Process?",
 "A formal model of sequential decision-making defined by states, actions, transition "
 "probabilities, a reward function, and a discount factor. The Markov property means the future "
 "depends only on the present state and action, not the full history — which is why my state "
 "summarises the situation in three features."),
("State the Bellman equation and explain it.",
 "Q*(s,a) = E[ r + γ max_a' Q*(s',a') ]. The value of an action equals the immediate reward plus "
 "the discounted best value obtainable from the next state. It expresses optimal long-term value "
 "recursively, and Q-learning solves it by iteratively updating Q toward this target."),
("What does the Q-value represent, and what is a DQN?",
 "Q(s,a) is the expected cumulative discounted reward of taking action a in state s and acting "
 "well afterwards. A Deep Q-Network approximates Q with a neural network so it can handle "
 "continuous states that a lookup table cannot."),
("Why a value-based method (DQN) rather than policy-gradient RL?",
 "My action space is tiny and discrete (three actions), which is exactly where value-based DQN is "
 "simple, sample-efficient, and stable. Policy-gradient methods shine with large or continuous "
 "action spaces and add variance and complexity I did not need."),
("How is PDR calculated, and why exclude despawn losses?",
 "PDR = delivered / (generated − despawn) × 100%. A despawn loss is when the carrier or "
 "destination vehicle drives off the map mid-route — an artefact of the finite simulated area, not "
 "a routing failure. Excluding it gives a 'true PDR' that measures routing quality fairly across "
 "all protocols, since the rule is applied identically to every one."),
("Why simulate in SUMO with TraCI?",
 "SUMO is a standard, validated microscopic traffic simulator that produces realistic, "
 "road-constrained mobility. TraCI lets my Python routing layer read vehicle positions and step "
 "the simulation. This cleanly separates realistic mobility (SUMO) from the routing logic I study "
 "(Python)."),
]
for i, (q, a) in enumerate(A, 1):
    qa(i, q, a)

h2("Section B — Design Justification")
B = [
("Why exactly these three state features?",
 "They capture the three things that intuitively drive a forwarding decision: how far the packet "
 "must still travel (distance), how many usable relays exist (willing-neighbour count), and how "
 "trustworthy they are (average reputation). Minimal state keeps the network tiny and learning "
 "fast, while still exposing progress, opportunity, and trust."),
("Why include an 'escape' (random) action?",
 "It is the degree of freedom the static baselines lack. Greedy and trust always push toward the "
 "destination or the best relay; when those lead into a dead-end or a loop, the agent needs a "
 "deliberate sideways/backward move to escape. The reward shaping teaches it to use escape only "
 "when greedy progress would be counter-productive."),
("Explain your reward function and why you used reward shaping.",
 "Per hop: r = −1 + 1.5×(distance closed), plus +200 on delivery, −30 for a loop, −100 for TTL "
 "expiry, −50 for despawn. Pure delivery reward is too sparse — the agent would rarely stumble "
 "onto a +200 and learn slowly. Shaping with per-hop progress gives a dense signal that guides it "
 "toward the destination from the very first hop."),
("How did you choose the specific reward magnitudes?",
 "They encode a priority ordering: delivery (+200) must dominate everything; TTL expiry (−100) is "
 "the worst routine outcome; despawn (−50) is bad but partly uncontrollable; the loop penalty "
 "(−30) must outweigh a typical positive progress step so loops are genuinely discouraged; the "
 "−1 per-step cost discourages wandering. They were tuned empirically and the policy is robust to "
 "moderate changes."),
("What is experience replay and why is it necessary?",
 "A buffer of past transitions from which I sample random minibatches to train. Consecutive "
 "routing steps are highly correlated; training on them in order destabilises the network. Random "
 "sampling decorrelates the data and reuses experience efficiently."),
("What is the target network and why have one?",
 "A copy of the Q-network whose weights are frozen and refreshed every 50 updates. It supplies a "
 "stable target r + γ max Q(s',·;θ⁻). Without it, the target moves every time the weights "
 "update, causing oscillation or divergence."),
("Why decay ε, and why so slowly (0.999)?",
 "Early on the agent knows nothing, so it must explore (high ε). As it learns, it should exploit "
 "(low ε). A slow decay keeps it exploring long enough to map the consequences of selfish nodes "
 "and loops before committing to a policy."),
("Why persist the network weights across runs (iov_brain.pth)?",
 "RL pays an up-front exploration cost; if I reset every run, that cost is never recovered. "
 "Persisting weights lets ε keep decaying across runs and the policy keep improving, so the agent "
 "transitions from exploration to exploitation and overtakes the static baselines by run 3."),
("Why abstract the physical layer with a unit-disk model instead of using ns-3 or OMNeT++/Veins?",
 "My research question is about the routing decision, not radio physics. A full-stack simulator "
 "adds fading, interference, and MAC contention that would obscure the routing comparison and, "
 "decisively, is far too slow for the hundreds of thousands of decisions a DQN needs to train. "
 "The unit-disk model isolates routing and runs on a laptop."),
("Why only one packet in flight at a time?",
 "To isolate the quality of each forwarding decision from queueing and congestion effects. It "
 "makes every packet an independent routing trial, so PDR reflects routing skill, not buffer "
 "management. I note congestion as future work."),
("Why are BTM and FCIM abstracted rather than fully implemented?",
 "I model the macroscopic routing constraint each imposes — global instant blacklisting for BTM, "
 "token-forced cooperation for FCIM — without the cryptography or ledger. Implementing real "
 "consensus would add processing latency unrelated to routing quality and would unfairly handicap "
 "those baselines. The abstraction yields a fair, like-for-like comparison of network-layer "
 "routing efficiency."),
("Why a 5×5 grid of 800×800 m specifically?",
 "A Manhattan grid is the standard abstraction of an urban street layout and creates exactly the "
 "local minima that stress geographic routing. 800×800 m with a 150 m range gives a multi-hop "
 "diameter (several hops across the map) while keeping the simulation fast and the topology "
 "interpretable."),
]
for i, (q, a) in enumerate(B, 1):
    qa(f"B{i}", q, a)

h2("Section C — Results & Analysis")
C = [
("What are your main results?",
 "DQN achieves the highest PDR at 10%, 30%, and 50% selfish nodes (62.75/45.52/27.84%), a close "
 "second at 70%, a stable ~7 s delay throughout, and zero selfish drops. The ordering is "
 "DQN > RP-IoV > BTM > FCIM ≈ Greedy > RBI."),
("Why does DQN win at moderate selfishness but RP-IoV at 70%?",
 "At moderate density there are local minima to escape but still enough willing neighbours to "
 "escape THROUGH — exactly where the learned escape action pays off. At 70% the willing set is so "
 "thin there is rarely a productive escape; RP-IoV's connectivity-first rule, which steers toward "
 "the densest neighbourhood, happens to be near-optimal in that sparse regime."),
("Why is DQN's delay higher and stable while the others' delay drops?",
 "A falling delay under rising selfishness is a symptom of failure: only one- or two-hop 'easy' "
 "deliveries survive, so the average shrinks. DQN keeps delivering longer multi-hop paths, so its "
 "delay stays around 7 s — positive evidence it sustains real routes rather than skimming easy "
 "wins."),
("Why is RBI the worst — even below the greedy control?",
 "RBI deliberately does not pre-filter selfish nodes; it relies on 'effort' scores to slowly "
 "de-prioritise them. Under fast vehicle turnover that convergence never catches up, so RBI routes "
 "into selfish nodes often — worse than blind greedy, which at least always heads for the "
 "destination."),
("Why does BTM beat FCIM?",
 "Once a selfish node is identified, BTM's permanent blacklisting removes it for good, whereas "
 "FCIM's selfish nodes keep dropping packets until they spend down their starting credits "
 "('initial-wealth latency'). Permanent exclusion beats a slow economic deterrent."),
("What does 'zero selfish drops' mean and who achieves it?",
 "It means the protocol never hands a packet to a selfish relay. DQN and RP-IoV achieve it because "
 "both remove selfish nodes from the candidate set before deciding — DQN via its willing-neighbour "
 "filter, RP-IoV via cluster monitoring."),
("Your learning curve is noisy at high selfishness — why, and is that a problem?",
 "With few willing neighbours, each run depends heavily on which vehicles happen to appear, so "
 "per-run PDR varies. It is not a problem for the claim: the trend is still upward at 50% and the "
 "low-density curve is cleanly monotone, showing genuine learning where there is room to learn."),
("How do you know the agent learns rather than getting lucky?",
 "Two pieces of evidence: ε decays to 0.01 by run 3, so later runs act on the learned policy not "
 "randomness; and PDR rises monotonically with experience (54%→72% at 10% selfish). Improvement "
 "tracks the exploration-to-exploitation transition, which is the fingerprint of learning."),
("Why is RP-IoV the strongest baseline?",
 "It combines proactive selfish pre-filtering (so zero selfish drops, fast) with connectivity-"
 "aware routing that steers toward well-connected neighbourhoods, which keeps paths available even "
 "when the graph is thin. That robustness is why it is the only baseline alive at 70%."),
("Could the agent be overfitting to this network?",
 "It learns a policy over a continuous 3-feature state, not a lookup of specific vehicles or "
 "positions, so it generalises across the constantly-changing vehicle population within a run. "
 "Testing transfer to a different map is acknowledged future work."),
]
for i, (q, a) in enumerate(C, 1):
    qa(f"C{i}", q, a)

h2("Section D — Tough / Critical Questions")
D = [
("Isn't the comparison unfair — DQN and RP-IoV pre-filter selfish nodes but the others don't?",
 "Pre-filtering is a property of each protocol's published design, not an advantage I granted. "
 "RBI by design relies on incentive convergence, BTM on reactive blacklisting, FCIM on economics; "
 "their selfish-drop counts ARE their mechanisms working as intended. I report those drops "
 "explicitly and transparently so the examiner can see exactly why each behaves as it does. The "
 "comparison holds the environment identical; the differences are the designs themselves."),
("By abstracting BTM and FCIM, didn't you cripple them?",
 "I removed only the cryptographic/consensus machinery, which adds latency unrelated to routing. "
 "I preserved the routing-relevant behaviour exactly: BTM still blacklists instantly and globally, "
 "FCIM still token-gates cooperation. If anything, removing consensus latency FLATTERS them, so my "
 "comparison is conservative in their favour, not against them."),
("Three state features is too simplistic — isn't that a weakness?",
 "It is a deliberate design choice that keeps the network tiny and trainable on a laptop, and it "
 "already beats far more complex heuristics. I openly list richer state (speed, heading, link "
 "lifetime, history) as the first future-work item, and I expect it to recover the small margin "
 "RP-IoV holds at 70%. Minimalism is a strength for a proof of concept."),
("No fixed seed, a single run — how trustworthy are these numbers?",
 "I report representative figures from one full matched comparison where all six protocols saw "
 "identical conditions. The qualitative ordering was stable across informal repetitions. I state "
 "candidly that formal significance testing over many seeds is needed and list it as future work; "
 "the ~2–5% run-to-run variation does not change the ordering or the conclusions."),
("DQN loses at 70% selfish — doesn't that defeat your thesis?",
 "No. My claim is robustness across the realistic range, and DQN wins at 10/30/50% and is a close "
 "second (11.94% vs 15.00%) at an extreme 70% — a density at which two-thirds of vehicles refuse to "
 "cooperate, which is arguably beyond realistic. I explain WHY it narrows: too few neighbours for "
 "escape to help. Honestly reporting the one case I don't win strengthens credibility."),
("Your best PDR is only ~63% — isn't that a poor result?",
 "Absolute PDR is bounded by a hard environment: random source-destination pairs across a "
 "multi-hop map, a 30-step TTL, single packet in flight, and up to 70% non-cooperators. The "
 "meaningful quantity is the RELATIVE gain — ~2.5× the greedy control and ~1.5× the best baseline "
 "at 30%. The numbers are comparative under identical conditions, not a deployment SLA."),
("How would this perform in a real deployment?",
 "The trends should hold — adaptive escape and selfish filtering are physics-independent — but "
 "absolute numbers would change once radio fading, interference, MAC contention, and congestion "
 "are added. Validating in a full-stack simulator and then on testbed hardware is the explicit "
 "next stage of the work."),
("DQN routing isn't new — Q-routing dates to 1994. What's your contribution?",
 "Q-routing learned per-neighbour delays in cooperative networks. My contribution is the specific "
 "combination: a DQN with selfish-node filtering, loop avoidance, and a discrete greedy/trust/"
 "escape action set, applied to the SELFISH-node problem, and benchmarked head-to-head against "
 "five distinct trust/incentive paradigms under controlled selfish densities — a comparison not "
 "previously assembled in one study."),
("Could a hand-coded heuristic with an escape rule match the DQN — is the learning necessary?",
 "A fixed escape rule would fire at the wrong times — the hard part is learning WHEN escape beats "
 "greedy progress, which depends on distance, density, and trust jointly. The DQN learns that "
 "state-dependent switching from the reward signal. Hand-tuning equivalent thresholds for every "
 "situation is exactly the brittleness I am avoiding; the learning curve (PDR rising with "
 "training) shows the policy is genuinely acquired."),
("How does the agent generalise to a road network it was not trained on?",
 "Because the policy is a function of three relative features, not of absolute positions or "
 "vehicle IDs, it is not tied to a specific map and adapts to the changing population within a "
 "run. Cross-map transfer is untested here and I flag it as future work, including transfer "
 "learning to fine-tune on new networks cheaply."),
]
for i, (q, a) in enumerate(D, 1):
    qa(f"D{i}", q, a)

h2("Section E — Limitations & Future Work")
E = [
("What are the main limitations of your work?",
 "An idealised unit-disk physical layer; a single packet in flight (no congestion); a minimal "
 "3-feature state; one grid topology with no fixed-seed statistics; and a static, independent "
 "selfish model. Each is a deliberate simplification for tractability and fairness, and each maps "
 "to a future-work direction."),
("If you continued this work, what would you do first?",
 "Enrich the state with mobility features (speed, heading, link lifetime) and upgrade the learner "
 "with Double DQN, prioritised replay, and a duelling architecture — the cheapest changes most "
 "likely to close the 70% gap with RP-IoV."),
("How would you handle colluding or adaptive selfish nodes?",
 "Model them as adversaries that adapt to evade detection, and cast the interaction as a "
 "multi-agent or adversarial learning problem, training the router against an adversary that also "
 "learns. This tests robustness against strategic, not just static, misbehaviour."),
("How would you make this deployable / decentralised?",
 "Run a lightweight per-vehicle policy instead of one global agent, sharing experience or weights "
 "intermittently via roadside units, and use transfer learning so a pre-trained policy fine-tunes "
 "quickly on each new environment."),
("How would you strengthen the evaluation?",
 "Many independent random seeds with confidence intervals and significance tests; larger and real "
 "city maps imported into SUMO; realistic offered load with multiple concurrent packets; and a "
 "full-stack physical/MAC model."),
("Is this contribution publishable, and what is its core message?",
 "Yes — the core message is that the long-standing separation between deciding WHOM to trust and "
 "deciding WHERE to route is unnecessary: a single small learned policy can do both, beating "
 "engineered heuristics across almost the whole range of selfish densities. That is a clear, "
 "defensible, and novel demonstration of principle."),
]
for i, (q, a) in enumerate(E, 1):
    qa(f"E{i}", q, a)

# ============================================================ 5. DEFENCE
pdf.add_page()
h1("5.  Defence Strategies")
bullet([
    "Lead with the one-page pitch (Section 1) if asked to 'introduce your work' — it frames everything.",
    "Always read delay WITH PDR. If asked why a baseline has 'low delay', say: that's mass failure, only easy packets survive.",
    "Own the 70% case. Don't hide that RP-IoV wins there — explain WHY (no room for escape) and that you win everywhere else.",
    "Reframe 'low absolute PDR' as relative gain under a deliberately hard, identical-for-all environment.",
    "For 'is the comparison fair?': stress that the environment is identical and each protocol behaves per its own published design; you report drops transparently.",
    "For the abstraction questions: you removed only physics/crypto irrelevant to routing, and you preserved each scheme's routing-relevant behaviour exactly.",
    "Turn limitations into strengths: every simplification was for tractability/fairness and maps to a concrete future-work item — show you understand the trade-offs.",
    "If stuck: state the principle, then say how you'd verify it experimentally. Reasoning > bluffing.",
    "Know your three numbers cold: 62.75 (10%), 45.52 (30%), and 'zero selfish drops, stable ~7 s delay'.",
])

# ============================================================ 6. QUICK REF
pdf.add_page()
h1("6.  Quick-Reference Sheet")

h2("Key parameters")
params = [
    ("Network", "5×5 Manhattan grid, 800×800 m, 200 m blocks"),
    ("Speed limit", "13.89 m/s (~50 km/h)"),
    ("Simulation horizon", "5000 s, step = 1 s"),
    ("Vehicles", "3334 total, 1 every 1.5 s"),
    ("Comm. range R", "150 m (unit-disk model)"),
    ("Packet TTL", "30 steps"),
    ("Selfish ratio p", "0.10 / 0.30 / 0.50 / 0.70"),
    ("DQN network", "3 → 24 → 24 → 3, ReLU"),
    ("γ / lr / batch", "0.95 / 0.001 / 32"),
    ("ε schedule", "1.0 → 0.01, decay 0.999"),
    ("Replay buffer", "2000; target update every 50"),
    ("Reward shaping λ", "1.5 (+200 deliver, −100 TTL, −50 despawn, −30 loop)"),
]
pdf.set_font("DejaVu", "", 10.5)
for k, v in params:
    cx()
    pdf.set_font("Sans", "B", 10)
    pdf.set_text_color(*NAVY)
    pdf.cell(45, 6.4, k)
    pdf.set_font("DejaVu", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(EPW - 45, 6.4, v)
space(2)

h2("Key formulae")
bullet([
    "Bellman:  Q*(s,a) = E[ r + γ · max_a' Q*(s',a') ]",
    "TD target:  y = r + γ · max_a' Q(s',a'; θ⁻)   (y = r if terminal)",
    "Loss:  L(θ) = ( y − Q(s,a; θ) )²",
    "Reward:  r = −1 + 1.5·(d_cur − d_next)  [+200 deliver, −30 loop, −100 TTL, −50 despawn]",
    "PDR  = delivered / (generated − despawn) × 100%",
    "RP-IoV node weight = 0.40·conn + 0.30·rep + 0.20·stability + 0.10·proximity",
])

h2("Glossary")
gloss = [
    ("VANET / IoV", "Vehicular Ad-hoc Network / Internet of Vehicles"),
    ("V2V / V2I / V2N", "Vehicle-to-Vehicle / -Infrastructure / -Network"),
    ("RL / DRL / DQN", "Reinforcement / Deep RL / Deep Q-Network"),
    ("MDP", "Markov Decision Process"),
    ("PDR / TTL", "Packet Delivery Ratio / Time-To-Live"),
    ("SUMO / TraCI", "Traffic simulator / its control interface"),
    ("RP-IoV/RBI/FCIM/BTM", "Reputation-penalty / game-theoretic / credit / blockchain baselines"),
    ("ε-greedy", "Explore with prob. ε, else exploit"),
    ("Experience replay", "Train on random past transitions"),
    ("Target network", "Frozen Q-copy giving stable targets"),
]
pdf.set_font("DejaVu", "", 10)
for k, v in gloss:
    cx()
    pdf.set_font("Sans", "B", 10)
    pdf.set_text_color(*NAVY)
    pdf.cell(48, 6.2, k)
    pdf.set_font("DejaVu", "", 10)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(EPW - 48, 6.2, v)
space(4)
pdf.set_font("DejaVu", "I", 10)
pdf.set_text_color(*GREY)
ctext(5.5, "Good luck. Know the one-page pitch, the three headline numbers, and the "
      "'delay-with-PDR' insight, and you can handle most of what the panel asks.")

out = "docs/Viva_Voce_Preparation_Guide.pdf"
pdf.output(out)
print("Wrote", out)
