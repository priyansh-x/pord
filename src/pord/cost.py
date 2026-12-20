"""Cost in the original currency and in rupees."""

from __future__ import annotations

from pathlib import Path

from pord.store import read_yaml


def load_prices(path: Path) -> dict:
    return read_yaml(path)


def trace_cost_usd(trace: dict, prices: dict) -> tuple[float, bool]:
    if trace.get("cost_original") is not None and str(trace.get("currency", "USD")).upper() == "USD":
        return float(trace["cost_original"]), False
    model = str(trace.get("model", ""))
    table = (prices.get("models") or {}).get(model)
    if not table:
        return 0.0, True
    cost = (
        trace.get("input_tokens", 0) * float(table["input_per_million"])
        + trace.get("output_tokens", 0) * float(table["output_per_million"])
    ) / 1_000_000
    return cost, bool(trace.get("tokens_estimated"))


def to_inr(amount_usd: float, prices: dict) -> float:
    return amount_usd * float(prices["usd_inr"])


def hosted_cost_per_thousand(avg_input: float, avg_output: float, model: str, prices: dict) -> float | None:
    table = (prices.get("models") or {}).get(model)
    if not table:
        return None
    per_request = (
        avg_input * float(table["input_per_million"]) + avg_output * float(table["output_per_million"])
    ) / 1_000_000
    return to_inr(per_request * 1000, prices)


def default_seconds_per_request(prices: dict) -> float:
    gpu = prices["gpu"]
    tokens = float(gpu.get("tokens_per_request", 32))
    tokens_per_second = float(gpu["tokens_per_second"])
    return tokens / max(tokens_per_second, 1)


def self_hosted_cost_per_thousand(
    prices: dict,
    utilisation: float,
    seconds_per_request: float | None = None,
) -> float:
    gpu = prices["gpu"]
    hourly = float(gpu["hourly_inr"])
    seconds = default_seconds_per_request(prices) if seconds_per_request is None else float(seconds_per_request)
    if seconds <= 0:
        raise ValueError("seconds per request must be positive")
    requests_per_hour = (3600 / seconds) * utilisation
    return hourly / requests_per_hour * 1000


def break_even_hourly_inr(target_cost_per_thousand: float, seconds_per_request: float, utilisation: float) -> float:
    """Highest GPU hourly price that still matches the baseline cost at this latency and utilisation."""
    if seconds_per_request <= 0:
        raise ValueError("seconds per request must be positive")
    requests_per_hour = (3600 / seconds_per_request) * utilisation
    return target_cost_per_thousand * requests_per_hour / 1000
