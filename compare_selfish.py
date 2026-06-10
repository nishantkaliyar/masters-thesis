import subprocess
import re
import sys
import os
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

RATIOS    = [0.10, 0.30, 0.50, 0.70]
BASELINES = [
    ("Greedy", "greedy_baseline.py"),
    ("RBI",    "rbi_baseline.py"),
    ("FCIM",   "fcim_baseline.py"),
    ("BTM",    "btm_baseline.py"),
    ("RP-IoV", "rpiov_baseline.py"),
]
WORK_DIR   = os.path.dirname(os.path.abspath(__file__))
CHECKPOINT = os.path.join(WORK_DIR, "compare_results.json")
MAX_WORKERS = 6


def run_script(script, selfish_ratio, brain_path=None):
    cmd = [sys.executable, script, str(selfish_ratio)]
    if brain_path:
        cmd.append(brain_path)
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WORK_DIR)
    out = r.stdout

    if "AGGREGATE" in out:
        pm = re.search(r'Mean PDR:\s+([\d.]+)%', out)
        dm = re.search(r'Mean Delay:\s+([\d.]+)s', out)
    else:
        pm = re.search(r'True Packet Delivery Ratio:([\d.]+)%', out)
        dm = re.search(r'Average Delivery Delay:\s+([\d.]+)', out)

    return (float(pm.group(1)) if pm else 0.0,
            float(dm.group(1)) if dm else 0.0)


def load_checkpoint():
    if os.path.exists(CHECKPOINT):
        with open(CHECKPOINT) as f:
            return {tuple(k.split('|')): tuple(v)
                    for k, v in json.load(f).items()}
    return {}


def save_checkpoint(results):
    with open(CHECKPOINT, 'w') as f:
        json.dump({'|'.join(k): list(v)
                   for k, v in results.items()}, f, indent=2)


results = load_checkpoint()
if results:
    print(f"[checkpoint] Loaded {len(results)} completed results", flush=True)

# Build task list, skipping anything already in checkpoint
tasks = []
for ratio in RATIOS:
    for name, script in BASELINES:
        if (name, str(ratio)) not in results:
            tasks.append((name, script, ratio, None))

    brain = os.path.join(WORK_DIR, f"iov_brain_sel{int(ratio*100)}.pth")
    # Always start DQN fresh for each ratio (remove stale brain if present)
    if ("DQN", str(ratio)) not in results:
        if os.path.exists(brain):
            os.remove(brain)
        tasks.append(("DQN", "dqn_model.py", ratio, brain))

print(f"Tasks remaining: {len(tasks)}", flush=True)

with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
    future_map = {
        ex.submit(run_script, script, ratio, brain): (name, ratio)
        for name, script, ratio, brain in tasks
    }
    for future in as_completed(future_map):
        name, ratio = future_map[future]
        try:
            pdr, delay = future.result()
        except Exception as e:
            print(f"  ERROR: {name} sel={int(ratio*100)}% — {e}", flush=True)
            pdr, delay = 0.0, 0.0
        results[(name, str(ratio))] = (pdr, delay)
        save_checkpoint(results)
        print(f"  DONE  {name:<10} sel={int(ratio*100):2d}%  "
              f"PDR={pdr:.2f}%  Delay={delay:.2f}s", flush=True)

# ── tables ────────────────────────────────────────────────────
PROTOCOLS = [n for n, _ in BASELINES] + ["DQN"]

def print_table(title, idx, unit):
    print(f"\n{'='*68}")
    print(f"  {title}")
    print(f"{'='*68}")
    hdr = f"{'Protocol':<10}" + "".join(
        f"  {'Sel '+str(int(r*100))+'%':>9}" for r in RATIOS)
    print(hdr)
    print("-" * len(hdr))
    for name in PROTOCOLS:
        row = f"{name:<10}"
        for ratio in RATIOS:
            val = results.get((name, str(ratio)), (0.0, 0.0))[idx]
            row += f"  {val:>8.2f}{unit}"
        print(row)

print_table("PDR (%) — higher is better",        0, "%")
print_table("Avg Delay (s) — lower is better",   1, "s")
print(f"{'='*68}")
