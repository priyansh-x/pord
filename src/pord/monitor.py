"""Re-score new traces and flag quality or cost changes against the last report."""

from __future__ import annotations

from typing import Any

from pord.stats import mean


def compare_to_report(
    previous: dict[str, Any],
    current: dict[str, Any],
    tolerance: float,
) -> dict[str, Any]:
    flags = []
    previous_quality = float((previous.get("quality") or {}).get("mean") or 0)
    current_quality = float((current.get("quality") or {}).get("mean") or 0)
    if current_quality + 1e-9 < previous_quality - tolerance:
        flags.append(
            f"quality fell from {previous_quality:.3f} to {current_quality:.3f}, beyond tolerance {tolerance}"
        )
    previous_cost = (previous.get("cost_inr_per_thousand") or {}).get("primary")
    current_cost = (current.get("cost_inr_per_thousand") or {}).get("primary")
    if previous_cost is not None and current_cost is not None and float(current_cost) > float(previous_cost) + 1e-9:
        flags.append(f"cost per 1,000 requests rose from INR {previous_cost} to INR {current_cost}")
    previous_fallback = float(previous.get("fallback_rate") or 0)
    current_fallback = float(current.get("fallback_rate") or 0)
    if current_fallback > previous_fallback + tolerance:
        flags.append(f"fallback rate rose from {previous_fallback:.2f} to {current_fallback:.2f}")
    by_language = []
    for language, stats in (current.get("quality_by_language") or {}).items():
        previous_stats = (previous.get("quality_by_language") or {}).get(language)
        if not previous_stats:
            continue
        if float(stats["mean"]) + 1e-9 < float(previous_stats["mean"]) - tolerance:
            flags.append(
                f"{language} quality fell from {previous_stats['mean']:.3f} to {stats['mean']:.3f}"
            )
        by_language.append(
            {
                "language": language,
                "previous": previous_stats["mean"],
                "current": stats["mean"],
                "n": stats["n"],
            }
        )
    return {
        "previous_quality": previous_quality,
        "current_quality": current_quality,
        "previous_n": previous.get("n"),
        "current_n": current.get("n"),
        "flags": flags,
        "status": "changed" if flags else "stable",
        "by_language": by_language,
        "mean_quality_delta": round(current_quality - previous_quality, 4),
        "note": "This compares a new scored set with the last held-out run. It does not change the route.",
    }


def recorded_quality(rows: list[dict[str, Any]]) -> float:
    return mean([float(row["quality"]) for row in rows])
