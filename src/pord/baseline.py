"""Record whether the baseline prompt was tuned, and refuse held-out tuning rows."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


UNTUNED_WARNING = (
    "A switch verdict against an untuned baseline may not hold. "
    "Tune the baseline prompt on train or validation rows, never on held-out rows, then score again."
)


def parse_tuned_flag(value: Any) -> bool | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "yes", "1"}:
        return True
    if text in {"false", "no", "0"}:
        return False
    raise ValueError("baseline_tuned must be true or false")


def tuning_ids_from_rows(rows: list[dict[str, Any]]) -> list[str]:
    ids = []
    for row in rows:
        trace_id = str(row.get("trace_id") or row.get("id") or "").strip()
        if trace_id:
            ids.append(trace_id)
    return ids


def read_tuning_ids(path: Path) -> list[str]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as handle:
            return tuning_ids_from_rows(list(csv.DictReader(handle)))
    if suffix in {".jsonl", ".json"}:
        rows = []
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                text = line.strip()
                if not text:
                    continue
                row = json.loads(text)
                if isinstance(row, dict):
                    rows.append(row)
                else:
                    rows.append({"id": row})
        return tuning_ids_from_rows(rows)
    ids = []
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if text:
            ids.append(text)
    return ids


def assert_tuning_ids_allowed(tuning_ids: list[str], split: dict[str, Any]) -> None:
    splits = split.get("splits") or {}
    heldout = set(splits.get("heldout") or [])
    allowed = set(splits.get("train") or []) | set(splits.get("validation") or [])
    heldout_hits = [trace_id for trace_id in tuning_ids if trace_id in heldout]
    if heldout_hits:
        raise ValueError(
            f"{len(heldout_hits)} tuning rows are in the held-out split. First held-out id: {heldout_hits[0]}. "
            "Baseline tuning may only use train or validation rows."
        )
    unknown = [trace_id for trace_id in tuning_ids if trace_id not in allowed]
    if unknown:
        raise ValueError(
            f"{len(unknown)} tuning rows are not in the train or validation split. First unknown id: {unknown[0]}."
        )


def build_tuning_record(
    tuned: bool | None,
    note: str,
    tuning_ids: list[str] | None,
    split: dict[str, Any] | None,
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "baseline_tuned": tuned,
        "note": (note or "").strip(),
        "tuning_ids": list(tuning_ids or []),
    }
    if tuned is True:
        if not record["note"]:
            raise ValueError("A tuned baseline needs a short note of how it was tuned.")
        if tuning_ids:
            if split is None:
                raise ValueError("Split the task before recording which rows were used to tune the baseline.")
            assert_tuning_ids_allowed(tuning_ids, split)
    if tuned is False and tuning_ids:
        raise ValueError("Tuning row ids apply only when the baseline prompt was tuned.")
    return record


def tuning_status(record: dict[str, Any] | None) -> str:
    if not record or "baseline_tuned" not in record or record.get("baseline_tuned") is None:
        return "not recorded"
    return "yes" if record.get("baseline_tuned") is True else "no"


def tuning_warning(status: str) -> str | None:
    if status in {"no", "not recorded"}:
        return UNTUNED_WARNING
    return None
