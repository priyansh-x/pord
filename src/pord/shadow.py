"""Score shadow-mode proxy logs against the task eval suite."""

from __future__ import annotations

from pathlib import Path

from pord.store import read_jsonl, read_yaml
from pord.workflow import _allowed_values


def compare_shadow(folder: Path) -> dict:
    log_path = folder / "proxy.jsonl"
    if not log_path.exists():
        return {"compared": 0, "note": "No proxy log yet."}
    suite = read_yaml(folder / "eval.yaml")
    allowed = _allowed_values(suite)
    rows = [row for row in read_jsonl(log_path) if row.get("stage") == "shadow" and row.get("candidate_output") is not None]
    agreed = 0
    candidate_valid = 0
    baseline_valid = 0
    for row in rows:
        baseline = str(row.get("baseline_output") or "").strip()
        candidate = str(row.get("candidate_output") or "").strip()
        if baseline == candidate:
            agreed += 1
        if not allowed or candidate in allowed:
            candidate_valid += 1
        if not allowed or baseline in allowed:
            baseline_valid += 1
    n = len(rows)
    return {
        "compared": n,
        "agreement_with_baseline": None if n == 0 else agreed / n,
        "candidate_valid_rate": None if n == 0 else candidate_valid / n,
        "baseline_valid_rate": None if n == 0 else baseline_valid / n,
        "note": "Shadow comparison uses the proxy log. It does not change live routing.",
    }
