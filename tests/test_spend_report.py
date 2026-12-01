import json
import pathlib
import tempfile
import subprocess

def create_jsonl_file(dir_path, filename, rows):
    path = dir_path / filename
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            json.dump(row, f)
            f.write("\n")
    return path

def test_spend_report_sums_per_call_and_receipts(tmp_path):
    # Setup experiment directory structure
    exp_dir = tmp_path / "exp"
    (exp_dir / "final" / "judged").mkdir(parents=True)
    (exp_dir / "receipts").mkdir(parents=True)

    # Create two task2 JSONL files with usage.cost entries
    rows1 = [
        {"usage": {"cost": 0.001, "in": 100, "out": 10}},
        {"usage": {"cost": 0.002, "in": 200, "out": 20}},
    ]
    rows2 = [
        {"usage": {"cost": 0.003, "in": 300, "out": 30}},
    ]
    create_jsonl_file(exp_dir / "final" / "judged", "task2_a.jsonl", rows1)
    create_jsonl_file(exp_dir / "final" / "judged", "task2_b.jsonl", rows2)

    # Create receipt files (cross‑check)
    receipt1 = {"cost_usd": 0.0015}
    receipt2 = {"cost_usd": 0.0025}
    with open(exp_dir / "receipts" / "judge_1.json", "w", encoding="utf-8") as f:
        json.dump(receipt1, f)
    with open(exp_dir / "receipts" / "judge_2.json", "w", encoding="utf-8") as f:
        json.dump(receipt2, f)

    # Run spend_report.py
    result = subprocess.run(
        ["python3", "spend_report.py", str(exp_dir)],
        capture_output=True,
        text=True,
        check=True,
    )

    # Expected per‑call sum: 0.001 + 0.002 + 0.003 = 0.006
    assert "judge MEASURED usd: 0.0060" in result.stdout
    # Expected receipt cross‑check sum: 0.0015 + 0.0025 = 0.0040
    assert "judge receipt cross-check: 0.0040" in result.stdout