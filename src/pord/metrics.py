"""Classification scores for a held-out run. These sit beside the pass rule."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from pord.evals import expected_record, score_json_record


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


def extraction_report(
    rows: list[dict[str, Any]],
    traces: dict[str, dict[str, Any]],
    suite: dict[str, Any],
    labels: dict[str, str],
) -> dict[str, Any]:
    criteria = [item for item in suite.get("criteria") or [] if item.get("type") == "json_record"]
    if not criteria:
        return {"available": False}
    criterion = criteria[0]
    scored_rows = []
    field_hits: dict[str, int] = defaultdict(int)
    field_total: dict[str, int] = defaultdict(int)
    schema_ok = 0
    exact_ok = 0
    for row in rows:
        trace = traces.get(row["trace_id"]) or {"id": row["trace_id"], "reference": row.get("reference")}
        if expected_record(trace, labels) is None and parse_label_record(row.get("label")) is None:
            continue
        labels_for_row = dict(labels)
        if row.get("label") and row["trace_id"] not in labels_for_row:
            labels_for_row[row["trace_id"]] = str(row["label"])
        scored = score_json_record(str(row.get("output") or ""), criterion, trace, labels_for_row)
        scored_rows.append(scored)
        if scored["schema_valid"]:
            schema_ok += 1
        if scored["exact_match"]:
            exact_ok += 1
        for field, matched in (scored.get("field_matches") or {}).items():
            field_total[field] += 1
            if matched:
                field_hits[field] += 1
    if not scored_rows:
        return {"available": False, "note": "No expected records, so extraction fields were not scored."}
    n = len(scored_rows)
    return {
        "available": True,
        "n": n,
        "schema_valid": round(schema_ok / n, 4),
        "exact_match": round(exact_ok / n, 4),
        "per_field": {
            field: round(field_hits[field] / field_total[field], 4) for field in sorted(field_total)
        },
    }


def parse_label_record(value: Any) -> dict[str, Any] | None:
    from pord.evals import parse_record

    return parse_record(value)
