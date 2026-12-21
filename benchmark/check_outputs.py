"""Check that every scored output file covers the held-out set exactly once."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "hinglish-support" / "data" / "logs.jsonl"
OUTPUTS = Path(__file__).resolve().parent / "outputs"
ROSTER = Path(__file__).resolve().parent / "roster.yaml"


def load_ids() -> tuple[set[str], set[str], set[str]]:
    train: set[str] = set()
    validation: set[str] = set()
    heldout: set[str] = set()
    with DATA.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            split = row.get("published_split")
            trace_id = str(row["id"])
            if split == "train":
                train.add(trace_id)
            elif split == "validation":
                validation.add(trace_id)
            elif split == "test":
                heldout.add(trace_id)
    return train, validation, heldout


def check_file(path: Path, heldout: set[str], forbidden: set[str]) -> list[str]:
    errors: list[str] = []
    seen: list[str] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            row = json.loads(line)
            trace_id = str(row.get("trace_id") or "")
            if not trace_id:
                errors.append(f"{path.name}:{line_no}: missing trace_id")
                continue
            if "output" not in row or "raw_output" not in row:
                errors.append(f"{path.name}:{line_no}: needs output and raw_output")
            seen.append(trace_id)
    counts: dict[str, int] = {}
    for trace_id in seen:
        counts[trace_id] = counts.get(trace_id, 0) + 1
    duplicates = sorted(trace_id for trace_id, count in counts.items() if count > 1)
    missing = sorted(heldout - set(seen))
    extra = sorted(set(seen) - heldout)
    leaked = sorted(set(seen) & forbidden)
    if len(heldout) != 300:
        errors.append(f"held-out set has {len(heldout)} ids, expected 300")
    if duplicates:
        errors.append(f"{path.name}: duplicate ids, first {duplicates[0]}")
    if missing:
        errors.append(f"{path.name}: missing {len(missing)} held-out ids, first {missing[0]}")
    if extra:
        errors.append(f"{path.name}: {len(extra)} ids are not held-out, first {extra[0]}")
    if leaked:
        errors.append(f"{path.name}: contains train or validation id {leaked[0]}")
    if len(seen) != 300 and not missing and not extra:
        errors.append(f"{path.name}: has {len(seen)} rows, expected 300")
    return errors


def main() -> int:
    if not DATA.exists():
        print(f"Missing {DATA}. Run python3 examples/hinglish-support/fetch.py first.")
        return 1
    train, validation, heldout = load_ids()
    roster = yaml.safe_load(ROSTER.read_text(encoding="utf-8"))
    incomplete = {
        item["id"]
        for item in roster["models"]
        if item.get("status") == "incomplete_not_scored"
    }
    files = sorted(OUTPUTS.glob("*.jsonl"))
    if not files:
        print(f"No output files in {OUTPUTS}")
        return 1
    errors: list[str] = []
    checked = 0
    for path in files:
        if path.stem in incomplete:
            rows = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            if len(rows) == 300:
                errors.append(f"{path.name}: roster still marks this run incomplete, but 300 rows are present")
            else:
                print(f"skip {path.name}: incomplete run, not a scored result ({len(rows)} rows)")
            continue
        file_errors = check_file(path, heldout, train | validation)
        if file_errors:
            errors.extend(file_errors)
        else:
            print(f"ok {path.name}")
            checked += 1
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Checked {checked} files against {len(heldout)} held-out ids.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
