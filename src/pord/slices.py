"""Where a candidate wins or loses against the baseline, and a cascade proposal."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


def failure_slice(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    base_rows = {row["trace_id"]: row for row in baseline.get("rows") or []}
    by_label: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    by_language: dict[str, list[tuple[dict[str, Any], dict[str, Any]]]] = defaultdict(list)
    for row in candidate.get("rows") or []:
        base = base_rows.get(row["trace_id"])
        if base is None or row.get("label") in (None, ""):
            continue
        pair = (base, row)
        by_label[str(row["label"])].append(pair)
        by_language[str(row.get("language") or "unknown")].append(pair)
    return {
        "by_label": {label: _slice_stats(pairs) for label, pairs in sorted(by_label.items())},
        "by_language": {language: _slice_stats(pairs) for language, pairs in sorted(by_language.items())},
    }


def propose_cascade(
    baseline: dict[str, Any],
    candidate: dict[str, Any],
    suite: dict[str, Any],
) -> dict[str, Any]:
    """Fall back when the candidate predicts a label it handles worse than the baseline.

    The weak labels are chosen on this held-out set, so the proposal needs a fresh
    check on new traces before anyone rolls it out.
    """
    from pord.evals import score_output

    base_rows = {row["trace_id"]: row for row in baseline.get("rows") or []}
    labels = {
        str(row["trace_id"]): str(row["label"])
        for row in candidate.get("rows") or []
        if row.get("label") not in (None, "")
    }
    allowed = _allowed_labels(suite, baseline, candidate)
    weak = _weak_predicted_labels(baseline, candidate, allowed)
    blended_rows = []
    fallbacks = 0
    for row in candidate.get("rows") or []:
        base = base_rows.get(row["trace_id"])
        if base is None:
            continue
        use_baseline = _prediction_key(row.get("output"), allowed) in weak
        chosen = base if use_baseline else row
        if use_baseline:
            fallbacks += 1
        scored = score_output(str(chosen.get("output") or ""), {"id": row["trace_id"]}, suite, labels, None)
        blended_rows.append(
            {
                "trace_id": row["trace_id"],
                "language": row.get("language"),
                "label": row.get("label"),
                "output": chosen.get("output"),
                "quality": scored["quality"],
                "must_pass": scored["must_pass"],
            }
        )
    n = len(blended_rows)
    fallback_rate = fallbacks / n if n else 0.0
    candidate_cost = (candidate.get("cost_inr_per_thousand") or {}).get("primary")
    baseline_cost = (baseline.get("cost_inr_per_thousand") or {}).get("primary")
    blended_cost = None
    if candidate_cost is not None and baseline_cost is not None:
        blended_cost = round((1 - fallback_rate) * float(candidate_cost) + fallback_rate * float(baseline_cost), 4)
    quality = sum(float(row["quality"]) for row in blended_rows) / n if n else 0.0
    must_pass = sum(1.0 if row["must_pass"] else 0.0 for row in blended_rows) / n if n else 0.0
    return {
        "candidate_id": candidate.get("candidate_id"),
        "weak_predicted_labels": sorted(weak),
        "fallback_rate": round(fallback_rate, 4),
        "quality": round(quality, 4),
        "must_pass_rate": round(must_pass, 4),
        "cost_inr_per_thousand": blended_cost,
        "n": n,
        "note": "Weak labels were chosen on this held-out set. Re-check the cascade on new traces before rollout.",
    }


def _allowed_labels(suite: dict[str, Any], baseline: dict[str, Any], candidate: dict[str, Any]) -> set[str]:
    for criterion in suite.get("criteria") or []:
        if criterion.get("type") == "allowed_values":
            return {str(item) for item in criterion.get("values") or []}
    labels = set()
    for row in [*(baseline.get("rows") or []), *(candidate.get("rows") or [])]:
        if row.get("label") not in (None, ""):
            labels.add(str(row["label"]))
    return labels


def _prediction_key(output: Any, allowed: set[str]) -> str:
    predicted = str(output or "").strip()
    if allowed and predicted not in allowed:
        return "(invalid)"
    return predicted


def _weak_predicted_labels(baseline: dict[str, Any], candidate: dict[str, Any], allowed: set[str]) -> set[str]:
    base_precision = _precision_by_prediction(baseline.get("rows") or [], allowed)
    cand_precision = _precision_by_prediction(candidate.get("rows") or [], allowed)
    weak = set()
    for label, stats in cand_precision.items():
        base = base_precision.get(label)
        if stats["n"] == 0:
            continue
        if base is None or stats["precision"] + 1e-9 < base["precision"]:
            weak.add(label)
    return weak


def _precision_by_prediction(rows: list[dict[str, Any]], allowed: set[str]) -> dict[str, dict[str, float]]:
    counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    for row in rows:
        if row.get("label") in (None, ""):
            continue
        predicted = _prediction_key(row.get("output"), allowed)
        counts[predicted][1] += 1
        if predicted == str(row["label"]):
            counts[predicted][0] += 1
    return {
        label: {"precision": correct / total, "n": total}
        for label, (correct, total) in counts.items()
        if total
    }


def _slice_stats(pairs: list[tuple[dict[str, Any], dict[str, Any]]]) -> dict[str, Any]:
    n = len(pairs)
    candidate_correct = 0
    baseline_correct = 0
    wins = 0
    losses = 0
    for base, row in pairs:
        label = str(row["label"])
        cand_ok = str(row.get("output") or "").strip() == label
        base_ok = str(base.get("output") or "").strip() == label
        candidate_correct += int(cand_ok)
        baseline_correct += int(base_ok)
        wins += int(cand_ok and not base_ok)
        losses += int(base_ok and not cand_ok)
    return {
        "n": n,
        "candidate_accuracy": round(candidate_correct / n, 4) if n else 0.0,
        "baseline_accuracy": round(baseline_correct / n, 4) if n else 0.0,
        "wins": wins,
        "losses": losses,
    }
