"""Recorded approvals for rollout stages. The tool never changes a stage on its own."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from pord.store import read_yaml, write_yaml

STAGES = {
    "baseline": 0.0,
    "shadow": 0.0,
    "canary": 0.05,
    "ramp-25": 0.25,
    "ramp-50": 0.50,
    "full": 1.0,
}


def approve_stage(path: Path, stage: str, approved_by: str, evidence: str) -> dict:
    if stage not in STAGES:
        raise ValueError(f"Unknown stage {stage}")
    if not approved_by.strip():
        raise ValueError("Approval needs the name of the person who approved it")
    current = read_yaml(path) if path.exists() else {"approvals": [], "stage": "baseline"}
    record = {
        "stage": stage,
        "traffic_share": STAGES[stage],
        "approved_by": approved_by,
        "approved_at": datetime.now(timezone.utc).isoformat(),
        "evidence": evidence,
    }
    approvals = list(current.get("approvals") or [])
    approvals.append(record)
    updated = {
        "stage": stage,
        "traffic_share": STAGES[stage],
        "approvals": approvals,
        "rollback_stage": current.get("stage", "baseline"),
    }
    write_yaml(path, updated)
    return updated


def rollback(path: Path, approved_by: str) -> dict:
    current = read_yaml(path) if path.exists() else {"stage": "baseline", "approvals": []}
    target = current.get("rollback_stage") or "baseline"
    return approve_stage(path, target if target in STAGES else "baseline", approved_by, "rollback")
