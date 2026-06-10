"""
Run DQN fresh at all 4 selfish ratios in parallel.
Captures per-run PDR and starting epsilon for each ratio.
Appends dqn_learning_all_ratios to extra_data.json.
"""
import subprocess, re, sys, os, json
from concurrent.futures import ThreadPoolExecutor, as_completed

WORK_DIR = os.path.dirname(os.path.abspath(__file__))
RATIOS   = [0.10, 0.30, 0.50, 0.70]


def run_dqn(ratio):
    brain = os.path.join(WORK_DIR, f"iov_brain_lc{int(ratio*100)}.pth")
    if os.path.exists(brain):
        os.remove(brain)
    r = subprocess.run(
        [sys.executable, "dqn_model.py", str(ratio), brain],
        capture_output=True, text=True, cwd=WORK_DIR)

    pdrs = [float(m.group(1))
            for m in re.finditer(r'Run \d+: PDR=([\d.]+)%', r.stdout)]
    eps  = [float(m.group(1))
            for m in re.finditer(r'RUN \d+/\d+ \| epsilon=([\d.]+)', r.stdout)]
    return ratio, pdrs, eps


print("Running DQN at 4 selfish ratios (2 parallel)...", flush=True)
results = {}
with ThreadPoolExecutor(max_workers=2) as ex:
    fmap = {ex.submit(run_dqn, r): r for r in RATIOS}
    for f in as_completed(fmap):
        ratio, pdrs, eps = f.result()
        results[str(ratio)] = {"pdrs": pdrs, "epsilons": eps}
        print(f"  sel={int(ratio*100):2d}%  PDRs={pdrs}", flush=True)

extra_path = os.path.join(WORK_DIR, "extra_data.json")
with open(extra_path) as f:
    extra = json.load(f)
extra["dqn_learning_all_ratios"] = results
with open(extra_path, "w") as f:
    json.dump(extra, f, indent=2)
print("Saved dqn_learning_all_ratios to extra_data.json")
