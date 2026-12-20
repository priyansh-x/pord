"""Uncertainty for held-out comparisons."""

from __future__ import annotations

import random


def mean(values: list[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def bootstrap_interval(values: list[float], seed: int = 7, rounds: int = 400) -> dict[str, float]:
    if not values:
        return {"low": 0.0, "high": 0.0, "mean": 0.0}
    rng = random.Random(seed)
    estimates = []
    n = len(values)
    for _ in range(rounds):
        sample = [values[rng.randrange(n)] for _ in range(n)]
        estimates.append(mean(sample))
    estimates.sort()
    low = estimates[int(0.025 * (rounds - 1))]
    high = estimates[int(0.975 * (rounds - 1))]
    return {"low": low, "high": high, "mean": mean(values)}


def paired_difference(candidate: list[float], baseline: list[float], seed: int = 7) -> dict[str, float]:
    diffs = [c - b for c, b in zip(candidate, baseline)]
    interval = bootstrap_interval(diffs, seed=seed)
    return interval
