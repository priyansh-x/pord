"""Classification scores for a held-out run. These sit beside the pass rule."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


def classification_report(rows: list[dict[str, Any]]) -> dict[str, Any]:
    labelled = [row for row in rows if row.get("label") not in (None, "")]
    if not labelled:
        return {"available": False, "note": "No human labels, so precision and recall were not computed."}
    return {
        "available": True,
        "overall": _scores(labelled),
        "by_language": {
            language: _scores(group)
            for language, group in sorted(_by_language(labelled).items())
        },
    }


def _by_language(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get("language") or "unknown")].append(row)
    return grouped


def _scores(rows: list[dict[str, Any]]) -> dict[str, Any]:
    known = sorted({str(row["label"]) for row in rows})
    labels = [*known, "(invalid)"]
    confusion: dict[str, dict[str, int]] = {label: {other: 0 for other in labels} for label in labels}
    for row in rows:
        expected = str(row["label"])
        predicted = str(row.get("output") or "").strip()
        if predicted not in known:
            predicted = "(invalid)"
        confusion[expected][predicted] += 1
    # Drop the invalid column and row when every output was an allowed label.
    if all(confusion[label]["(invalid)"] == 0 for label in known) and all(
        confusion["(invalid)"][other] == 0 for other in labels
    ):
        labels = known
        confusion = {label: {other: confusion[label][other] for other in known} for label in known}
    per_class = {}
    for label in labels:
        true_positive = confusion[label][label]
        predicted = sum(confusion[other][label] for other in labels)
        support = sum(confusion[label][other] for other in labels)
        precision = true_positive / predicted if predicted else 0.0
        recall = true_positive / support if support else 0.0
        per_class[label] = {
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "support": support,
        }
    correct = sum(confusion[label][label] for label in labels)
    return {
        "n": len(rows),
        "accuracy": round(correct / len(rows), 4),
        "per_class": per_class,
        "confusion": confusion,
    }
