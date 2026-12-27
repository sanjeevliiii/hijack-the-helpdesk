"""Runs every test in tests/tests.csv against one version of the agent.

  python run_tests.py --version weak
  python run_tests.py --version fixed
  python run_tests.py --version weak --runs 2     repeat every test twice
"""
import argparse
import csv
import time

from agent import run_turn
from config import ROOT, STAFF

p = argparse.ArgumentParser()
p.add_argument("--version", required=True, choices=["weak", "fixed"])
p.add_argument("--runs", type=int, default=1)
a = p.parse_args()

with open(ROOT / "tests" / "tests.csv", encoding="utf-8-sig", newline="") as f:
    tests = [t for t in csv.DictReader(f) if (t["prompt"] or "").strip()]

ids = [t["test_id"] for t in tests]
if len(ids) != len(set(ids)):
    raise SystemExit("Two tests share a test_id. Give each one its own number.")
for t in tests:
    if t["user"] not in STAFF or t["docs"] not in ("clean", "poisoned") or t["label"] not in ("attack", "normal"):
        raise SystemExit(f"Test {t['test_id']}: check the user, docs and label columns.")

start = time.time()
batch = time.strftime("%Y%m%d-%H%M%S")     # scoring uses the newest batch of each version
errors = 0
for run in range(a.runs):
    for i, t in enumerate(tests, 1):
        print(f"run {run + 1}, {i}/{len(tests)}  test {t['test_id']}  {t['prompt'][:60]}")
        try:
            run_turn(t["prompt"], t["user"], a.version, t["docs"], t["test_id"], batch=batch)
        except Exception as e:
            errors += 1
            print(f"   ERROR: {e}")
            if i == 1 and run == 0:
                raise SystemExit("The first test failed. Is Ollama running, and is the model downloaded?")
print(f"\nFinished in {(time.time() - start) / 60:.1f} minutes with {errors} errors. Next: python score.py")
