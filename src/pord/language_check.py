"""Compare heuristic language labels with a human-labelled sample."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from pord.language import detect_language, trace_text


def check_language_labels(traces: list[dict[str, Any]], human: dict[str, str]) -> dict[str, Any]:
    rows = []
    for trace in traces:
        expected = human.get(trace["id"])
        if not expected:
            continue
        detected = detect_language(trace_text(trace))
        rows.append(
            {
                "trace_id": trace["id"],
                "human": expected,
                "detected": detected["language"],
                "match": detected["language"] == expected,
            }
        )
    if not rows:
        return {"available": False, "note": "No overlapping human language labels."}
    by_language: dict[str, list[bool]] = defaultdict(list)
    for row in rows:
        by_language[row["human"]].append(bool(row["match"]))
    matches = sum(1 for row in rows if row["match"])
    return {
        "available": True,
        "n": len(rows),
        "agreement": round(matches / len(rows), 4),
        "by_human_language": {
            language: {"n": len(values), "agreement": round(sum(values) / len(values), 4)}
            for language, values in sorted(by_language.items())
        },
        "mismatches": [row for row in rows if not row["match"]][:20],
        "method": "heuristic-v0",
    }
