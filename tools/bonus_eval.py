#!/usr/bin/env python3
"""Bonus runs: score one adapter (or the base) with the same settings as step 3 (k=3, T=0.7).

    python tools/bonus_eval.py --name base --runs sql:zero orders:zero
    python tools/bonus_eval.py --name both --adapter adapters/both-lora --runs tool:zero sql:zero orders:zero

Suites: tool / sql = the LogiX dev tasks; orders = 60 items of examples/free/orders.jsonl (JSON extraction,
a task no adapter here was trained on: the regression check when both contracts are trained).
Writes results/bonus/<name>-<suite>-<mode>.json, so the main results/ files are never overwritten.
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from labkit import custom, data, evaluate  # noqa: E402
from labkit.generate import HFBackend  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--adapter")
ap.add_argument("--runs", nargs="+", required=True, help="suite:mode, e.g. tool:zero sql:few orders:zero")
ap.add_argument("--limit", type=int)
a = ap.parse_args()

(ROOT / "results" / "bonus").mkdir(parents=True, exist_ok=True)
backend = HFBackend(adapter=str(ROOT / a.adapter) if a.adapter else None)
rows = []
for spec in a.runs:
    suite, mode = spec.split(":")
    if suite == "orders":
        if not (ROOT / "examples/free/orders.jsonl").exists():
            subprocess.run([sys.executable, str(ROOT / "examples/free/make_orders.py")], check=True)
        bench = custom.Bench("examples/free/orders.jsonl", default_scorer="json")
        r = custom.evaluate(backend, bench, bench.items[: a.limit or 60], mode="zero", k=3)
    else:
        tasks = [t for t in data.load_tasks() if t["split"] == "dev" and t["contract"] == suite]
        r = evaluate.run(backend, tasks[: a.limit], suite, mode=mode, k=3)
    r["name"] = f"{a.name}-{suite}-{mode}"
    r["adapter"] = a.adapter
    evaluate.save(r, "bonus/" + r["name"])
    rows.append(r)
print(evaluate.table(rows))
