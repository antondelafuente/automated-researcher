#!/usr/bin/env python3
"""
spend_report.py — compute the measured judge spend for an experiment.

Original implementation summed the per‑receipt `cost_usd` fields, which under‑counts
when the judge driver is relaunched because receipt files are overwritten.
This version computes the authoritative spend by summing the `usage.cost` field
from every row in the `final/judged/task2_*.jsonl` files (including retries).
It also retains a cross‑check that sums the receipt files, printing both values.

Usage:
    python spend_report.py [experiment_dir]

If no directory is supplied, the current working directory is used.
"""

import json
import sys
import pathlib
import glob

def sum_per_call_cost(exp_dir: pathlib.Path) -> float:
    """Sum usage.cost from all judged task2 JSONL rows."""
    total = 0.0
    pattern = str(exp_dir / "final" / "judged" / "task2_*.jsonl")
    for file_path in glob.glob(pattern):
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue  # skip malformed lines
                usage = row.get("usage", {})
                cost = usage.get("cost")
                if isinstance(cost, (int, float)):
                    total += float(cost)
    return total

def sum_receipt_cost(exp_dir: pathlib.Path) -> float:
    """Sum cost_usd from all receipt JSON files (cross‑check)."""
    total = 0.0
    pattern = str(exp_dir / "receipts" / "judge_*.json")
    for receipt_path in glob.glob(pattern):
        try:
            with open(receipt_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                cost = data.get("cost_usd")
                if isinstance(cost, (int, float)):
                    total += float(cost)
        except (FileNotFoundError, json.JSONDecodeError):
            continue
    return total

def main():
    exp_dir = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    if not exp_dir.is_dir():
        print(f"ERROR: experiment directory '{exp_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)

    per_call_usd = sum_per_call_cost(exp_dir)
    receipt_usd = sum_receipt_cost(exp_dir)

    # Compute auxiliary stats for reporting
    # Count rows and calls for informational output
    rows = 0
    calls = 0
    pattern = str(exp_dir / "final" / "judged" / "task2_*.jsonl")
    for file_path in glob.glob(pattern):
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                rows += 1
                usage = row.get("usage", {})
                if "cost" in usage:
                    calls += 1

    # Token counts (optional, may be missing)
    tok_in = 0
    tok_out = 0
    for file_path in glob.glob(pattern):
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                usage = row.get("usage", {})
                tok_in += int(usage.get("in", 0))
                tok_out += int(usage.get("out", 0))

    print(f"judge MEASURED usd: {per_call_usd:.4f} calls {calls} rows {rows} tok_in {tok_in:,} tok_out {tok_out:,}")
    print(f"judge receipt cross-check: {receipt_usd:.4f}")

if __name__ == "__main__":
    main()