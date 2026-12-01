#!/usr/bin/env bash
# stage_judge.sh — driver for the judge stage.
#
# Original behavior wrote receipts as:
#   $PY judge_task2.py ... --receipt $F/receipts/judge_cycle_$cycle.json
# which overwrote previous runs because the cycle counter always started at 1.
#
# This version appends a unique run stamp (epoch seconds) to each receipt filename,
# ensuring that relaunches cannot clobber earlier receipts.
#
# Usage (as in existing drivers):
#   for cycle in $(seq 1 80); do
#     $PY judge_task2.py --rows-file ... --receipt "$F/receipts/judge_cycle_${RUN_STAMP}_$cycle.json"
#   done
#
# The RUN_STAMP is generated once per script invocation. If the environment already
# provides a RUN_STAMP (e.g. from a higher‑level orchestrator), it is reused; otherwise we
# fall back to the current epoch seconds.

set -euo pipefail

# Generate a unique stamp for this driver invocation if not already set.
if [ -z "${RUN_STAMP:-}" ]; then
  RUN_STAMP=$(date +%s)
fi

# Example loop – callers should replace the placeholder with their actual logic.
# The loop is kept here for illustration; real drivers will have their own
# processing before invoking judge_task2.py.
for cycle in $(seq 1 80); do
  # The variable F should be set by the caller to the experiment's root directory.
  # The variable PY should point to the Python interpreter (or wrapper) used for the task.
  receipt_path="${F}/receipts/judge_cycle_${RUN_STAMP}_$cycle.json"
  $PY judge_task2.py --rows-file "${F}/data/rows_${cycle}.json" --receipt "$receipt_path"
done