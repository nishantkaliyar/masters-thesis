"""
Collect two datasets not captured in compare_results.json:
  1. Selfish-drop counts per protocol at 30% selfish (for suppression bar chart)
  2. DQN per-run PDR/delay/hops/epsilon (for learning-curve graph)
Saves to extra_data.json.
"""
import subprocess, re, sys, os, json
from concurrent.futures import ThreadPoolExecutor, as_completed

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
SELFISH  = "0.30"

PROTOCOLS = [
    ("Greedy", "greedy_baseline.py"),
    ("RBI",    "rbi_baseline.py"),
    ("FCIM",   "fcim_baseline.py"),
    ("BTM",    "btm_baseline.py"),
    ("RP-IoV", "rpiov_baseline.py"),
]

def run_baseline(name, script):
    r = subprocess.run([sys.executable, script, SELFISH],
                       capture_output=True, text=True, cwd=WORK_DIR)
    m = re.search(r'Dropped by Selfish Nodes:\s+(\d+)', r.stdout)
    return name, int(m.group(1)) if m else 0

# ── selfish drops (baselines in parallel) ────────────────────
print("Collecting selfish-drop counts at 30% selfish ...", flush=True)
selfish_drops = {"RP-IoV": 0, "DQN": 0}   # both pre-filter selfish nodes

with ThreadPoolExecutor(max_workers=5) as ex:
    fmap = {ex.submit(run_baseline, n, s): n for n, s in PROTOCOLS}
    for f in as_completed(fmap):
        name, drops = f.result()
        selfish_drops[name] = drops
        print(f"  {name:<10} {drops} drops", flush=True)

# ── DQN learning curve (fresh brain at 30%) ──────────────────
brain = os.path.join(WORK_DIR, "iov_brain_lc.pth")
if os.path.exists(brain):
    os.remove(brain)

print("\nRunning DQN — 5 runs at 30% selfish ...", flush=True)
r = subprocess.run([sys.executable, "dqn_model.py", SELFISH, brain],
                   capture_output=True, text=True, cwd=WORK_DIR)

run_pdrs, run_delays, run_hops, run_eps = [], [], [], []
for m in re.finditer(
        r'Run \d+: PDR=([\d.]+)%\s+Delay=([\d.]+)s\s+Hops=([\d.]+)', r.stdout):
    run_pdrs.append(float(m.group(1)))
    run_delays.append(float(m.group(2)))
    run_hops.append(float(m.group(3)))

for m in re.finditer(r'RUN \d+/\d+ \| epsilon=([\d.]+)', r.stdout):
    run_eps.append(float(m.group(1)))

print(f"  PDRs per run : {run_pdrs}")
print(f"  Epsilons     : {run_eps}")

out = {
    "selfish_drops_30pct": selfish_drops,
    "dqn_learning": {
        "pdrs": run_pdrs, "delays": run_delays,
        "hops": run_hops, "epsilons": run_eps,
    },
}
with open(os.path.join(WORK_DIR, "extra_data.json"), "w") as f:
    json.dump(out, f, indent=2)
print("\nSaved extra_data.json")
