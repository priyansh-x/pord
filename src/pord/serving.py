"""Serving-cost worksheet. The operator's GPU quote can replace the default table."""

from __future__ import annotations

from typing import Any

THROUGHPUT_FIELDS = (
    "requests_per_second",
    "batch_size",
    "hardware",
    "hourly_inr",
    "price_source",
)
NOTEBOOK_MARKERS = ("colab", "kaggle")


def throughput_record(candidate_or_run: dict[str, Any] | None) -> dict[str, Any] | None:
    if not candidate_or_run:
        return None
    nested = candidate_or_run.get("measured_throughput")
    if isinstance(nested, dict) and nested:
        return dict(nested)
    flat = {
        "requests_per_second": candidate_or_run.get("throughput_requests_per_second"),
        "batch_size": candidate_or_run.get("throughput_batch_size"),
        "hardware": candidate_or_run.get("throughput_hardware"),
        "hourly_inr": candidate_or_run.get("throughput_hourly_inr"),
        "price_source": candidate_or_run.get("throughput_price_source"),
        "serving_setup": candidate_or_run.get("throughput_serving_setup"),
    }
    if any(value not in (None, "") for value in flat.values()):
        return flat
    return None


def missing_throughput_fields(record: dict[str, Any] | None) -> list[str]:
    if not record:
        return list(THROUGHPUT_FIELDS)
    missing = []
    for field in THROUGHPUT_FIELDS:
        value = record.get(field)
        if value in (None, ""):
            missing.append(field)
    return missing


def is_startup_serving_setup(record: dict[str, Any]) -> bool:
    setup = str(record.get("serving_setup") or "").strip().lower()
    hardware = str(record.get("hardware") or "").strip().lower()
    if any(marker in hardware or marker in setup for marker in NOTEBOOK_MARKERS):
        return False
    return setup in {"startup", "own", "startup_serving"}


def apply_measured_throughput(run: dict[str, Any], record: dict[str, Any] | None = None) -> dict[str, Any]:
    cost = dict(run.get("cost_inr_per_thousand") or {})
    throughput = record if record is not None else throughput_record(run)
    if not throughput:
        return cost
    missing = missing_throughput_fields(throughput)
    note = {
        "requests_per_second": throughput.get("requests_per_second"),
        "batch_size": throughput.get("batch_size"),
        "hardware": throughput.get("hardware"),
        "hourly_inr": throughput.get("hourly_inr"),
        "price_source": throughput.get("price_source"),
        "serving_setup": throughput.get("serving_setup"),
        "missing": missing,
    }
    if missing:
        note["note"] = "Measured throughput is incomplete. Missing: " + ", ".join(missing) + ". The decision cost is unchanged."
        cost["measured_throughput"] = note
        return cost
    utilisation = float(run.get("utilisation", 0.5))
    implied = round(
        worksheet_cost_per_thousand(
            float(throughput["hourly_inr"]),
            utilisation,
            float(throughput["requests_per_second"]),
        ),
        4,
    )
    note["primary"] = implied
    note["utilisation"] = utilisation
    startup = is_startup_serving_setup(throughput)
    if startup and cost.get("method") in {"gpu", "measured_latency", "measured_throughput"}:
        cost["table_primary"] = cost.get("table_primary", cost.get("primary"))
        cost["primary"] = implied
        cost["method"] = "measured_throughput"
        note["note"] = (
            "Decision cost uses measured throughput on the startup's own serving setup. "
            f"Price source: {throughput.get('price_source')}."
        )
    elif startup:
        note["note"] = (
            f"Measured throughput implies INR {implied}/1k. "
            "The decision cost above keeps its current basis."
        )
    else:
        hardware = throughput.get("hardware") or "unrecorded hardware"
        note["note"] = (
            f"Measured throughput on {hardware} implies INR {implied}/1k. "
            "This is a note. A Colab or Kaggle batched pass, or any setup not recorded as the startup's own serving hardware, "
            "does not replace the decision cost."
        )
    cost["measured_throughput"] = note
    return cost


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
    if not quote or cost.get("method") not in {"gpu", "measured_latency", "measured_throughput", "serving_quote"}:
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
