"""Serving-cost worksheet. The operator's GPU quote can replace the default table."""

from __future__ import annotations

from typing import Any


def worksheet_cost_per_thousand(hourly_inr: float, utilisation: float, requests_per_second: float) -> float:
    if hourly_inr < 0:
        raise ValueError("hourly GPU price cannot be negative")
    if utilisation <= 0 or utilisation > 1:
        raise ValueError("utilisation must be above 0 and at most 1")
    if requests_per_second <= 0:
        raise ValueError("requests per second must be positive")
    requests_per_hour = requests_per_second * 3600 * utilisation
    return hourly_inr / requests_per_hour * 1000


def apply_serving_quote(run: dict[str, Any], quote: dict[str, Any] | None) -> dict[str, Any]:
    cost = dict(run.get("cost_inr_per_thousand") or {})
    if not quote or cost.get("method") not in {"gpu", "measured_latency", "serving_quote"}:
        return cost
    override = ((quote.get("candidates") or {}).get(run.get("candidate_id")) or {})
    requests_per_second = override.get("requests_per_second", quote.get("requests_per_second"))
    hourly = override.get("hourly_inr", quote.get("hourly_inr"))
    utilisation = override.get("utilisation", quote.get("utilisation"))
    if requests_per_second is None or hourly is None or utilisation is None:
        return cost
    quoted = round(worksheet_cost_per_thousand(float(hourly), float(utilisation), float(requests_per_second)), 4)
    cost["table_primary"] = cost.get("table_primary", cost.get("primary"))
    cost["serving_quote"] = {
        "primary": quoted,
        "hourly_inr": float(hourly),
        "utilisation": float(utilisation),
        "requests_per_second": float(requests_per_second),
        "note": quote.get("note") or "Operator serving quote.",
    }
    cost["primary"] = quoted
    cost["method"] = "serving_quote"
    return cost
