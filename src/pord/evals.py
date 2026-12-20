"""Score outputs against a versioned eval suite and human labels."""

from __future__ import annotations

import json
import re
from typing import Any


def score_output(
    output: str,
    trace: dict[str, Any],
    suite: dict[str, Any],
    labels: dict[str, str],
    judge_verdicts: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    criterion_results = []
    must_pass_ok = True
    weighted_total = 0.0
    weight_sum = 0.0
    for criterion in suite.get("criteria") or []:
        passed, detail = _check(criterion, output, trace, labels, judge_verdicts)
        criterion_results.append(
            {
                "id": criterion["id"],
                "passed": passed,
                "detail": detail,
                "must_pass": bool(criterion.get("must_pass")),
                "weight": float(criterion.get("weight", 1)),
            }
        )
        if criterion.get("must_pass") and not passed:
            must_pass_ok = False
        weight = float(criterion.get("weight", 1))
        weighted_total += weight * (1.0 if passed else 0.0)
        weight_sum += weight
    quality = weighted_total / weight_sum if weight_sum else 0.0
    return {
        "quality": quality,
        "must_pass": must_pass_ok,
        "criteria": criterion_results,
    }


def _check(
    criterion: dict[str, Any],
    output: str,
    trace: dict[str, Any],
    labels: dict[str, str],
    judge_verdicts: dict[str, dict[str, Any]] | None = None,
) -> tuple[bool, str]:
    kind = criterion.get("type")
    text = (output or "").strip()
    if kind == "allowed_values":
        allowed = [str(item) for item in criterion.get("values") or []]
        return text in allowed, f"output={text!r}"
    if kind == "label_match":
        expected = labels.get(trace["id"])
        if expected is None:
            return False, "no human label"
        return text == expected, f"expected={expected!r} output={text!r}"
    if kind == "exact":
        expected = str(criterion.get("value", ""))
        return text == expected, f"expected={expected!r}"
    if kind == "regex":
        pattern = str(criterion.get("pattern", ""))
        return re.search(pattern, text) is not None, f"pattern={pattern}"
    if kind == "max_length":
        limit = int(criterion.get("value", 0))
        return len(text) <= limit, f"length={len(text)}"
    if kind == "json_fields":
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return False, "output is not JSON"
        expected = criterion.get("value")
        if not isinstance(parsed, dict) or not isinstance(expected, dict):
            return False, "json_fields needs an object output and an expected object"
        mismatched = [field for field, value in expected.items() if parsed.get(field) != value]
        return not mismatched, f"mismatched={mismatched}"
    if kind == "json_schema":
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return False, "output is not JSON"
        required = criterion.get("required") or []
        missing = [field for field in required if field not in parsed]
        return not missing, f"missing={missing}"
    if kind == "min_length":
        limit = int(criterion.get("value", 0))
        return len(text) >= limit, f"length={len(text)}"
    if kind == "judge":
        verdict = (judge_verdicts or {}).get(criterion["id"])
        if verdict is None:
            return False, "judge verdict missing"
        return bool(verdict.get("passed")), str(verdict.get("reason", ""))
    return False, f"unknown criterion type {kind}"


def load_labels(rows: list[dict[str, Any]]) -> dict[str, str]:
    labels = {}
    for row in rows:
        trace_id = str(row.get("trace_id") or row.get("id"))
        value = row.get("value") or row.get("label")
        if value is None:
            continue
        labels[trace_id] = str(value).strip()
    return labels
