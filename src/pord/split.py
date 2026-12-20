"""Grouped, seeded, language-aware splits. Held-out examples are never used for training."""

from __future__ import annotations

import hashlib
import random
from collections import defaultdict
from typing import Any


def group_key(trace: dict[str, Any]) -> str:
    if trace.get("conversation_id"):
        return f"conversation:{trace['conversation_id']}"
    text = " ".join(message.get("content", "") for message in trace.get("input_messages") or [])
    normalised = " ".join(text.lower().split())
    digest = hashlib.sha256(normalised.encode("utf-8")).hexdigest()[:16]
    return f"input:{digest}"


def make_split(
    traces: list[dict[str, Any]],
    seed: int = 7,
    train_ratio: float = 0.6,
    validation_ratio: float = 0.2,
    min_language_n: int = 20,
) -> dict[str, Any]:
    challenge_groups = {
        group_key(trace)
        for trace in traces
        if str((trace.get("tags") or {}).get("challenge", "")).lower() in {"1", "true", "yes"}
    }
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for trace in traces:
        if group_key(trace) in challenge_groups:
            continue
        groups[group_key(trace)].append(trace)

    by_language: dict[str, list[str]] = defaultdict(list)
    for key, members in groups.items():
        language = _majority_language(members)
        by_language[language].append(key)

    rng = random.Random(seed)
    assignment: dict[str, str] = {}
    for language, keys in by_language.items():
        keys = list(keys)
        rng.shuffle(keys)
        n = len(keys)
        n_train = int(n * train_ratio)
        n_val = int(n * validation_ratio)
        if n >= 3:
            n_train = max(1, n_train)
            n_val = max(1, n_val)
            if n_train + n_val >= n:
                n_val = 1
                n_train = max(1, n - 2)
        for index, key in enumerate(keys):
            if index < n_train:
                assignment[key] = "train"
            elif index < n_train + n_val:
                assignment[key] = "validation"
            else:
                assignment[key] = "heldout"

    splits = {"train": [], "validation": [], "heldout": [], "challenge": []}
    for trace in traces:
        key = group_key(trace)
        if key in challenge_groups:
            splits["challenge"].append(trace["id"])
        else:
            splits[assignment[key]].append(trace["id"])

    warnings = _warnings(traces, splits, min_language_n)
    return {
        "seed": seed,
        "train_ratio": train_ratio,
        "validation_ratio": validation_ratio,
        "grouping": "conversation_id, otherwise normalised input text",
        "splits": splits,
        "counts": {name: len(ids) for name, ids in splits.items()},
        "counts_by_language": _counts_by_language(traces, splits),
        "warnings": warnings,
    }


def split_from_tag(traces: list[dict[str, Any]], field: str, min_language_n: int = 20) -> dict[str, Any]:
    """Use a split already published with the data. `test` is stored as held-out."""
    names = {"train": "train", "validation": "validation", "test": "heldout", "heldout": "heldout"}
    splits = {"train": [], "validation": [], "heldout": [], "challenge": []}
    missing = 0
    for trace in traces:
        raw = str((trace.get("tags") or {}).get(field) or "")
        target = names.get(raw)
        if target is None:
            missing += 1
            continue
        splits[target].append(trace["id"])
    if missing:
        raise ValueError(f"{missing} traces have no usable {field} tag")
    if not splits["heldout"]:
        raise ValueError("Published split has no held-out examples")
    warnings = _warnings(traces, splits, min_language_n)
    warnings.append(f"Split was taken from the published {field} field, not from pord's seeded split.")
    return {
        "seed": None,
        "grouping": f"published tag {field}",
        "splits": splits,
        "counts": {name: len(ids) for name, ids in splits.items()},
        "counts_by_language": _counts_by_language(traces, splits),
        "warnings": warnings,
    }


def assert_no_leakage(traces: list[dict[str, Any]], split: dict[str, Any]) -> None:
    id_to_group = {trace["id"]: group_key(trace) for trace in traces}
    seen: dict[str, str] = {}
    for split_name, ids in split["splits"].items():
        for trace_id in ids:
            key = id_to_group[trace_id]
            if key in seen and seen[key] != split_name:
                raise ValueError(f"Group {key} leaked across {seen[key]} and {split_name}")
            seen[key] = split_name


def _majority_language(members: list[dict[str, Any]]) -> str:
    counts: dict[str, int] = defaultdict(int)
    for trace in members:
        counts[str(trace.get("language") or "unknown")] += 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]


def _counts_by_language(traces: list[dict[str, Any]], splits: dict[str, list[str]]) -> dict:
    lookup = {trace["id"]: trace.get("language", "unknown") for trace in traces}
    result = {}
    for name, ids in splits.items():
        counts: dict[str, int] = defaultdict(int)
        for trace_id in ids:
            counts[str(lookup[trace_id])] += 1
        result[name] = dict(counts)
    return result


def _warnings(traces: list[dict[str, Any]], splits: dict[str, list[str]], min_language_n: int) -> list[str]:
    warnings = []
    heldout = set(splits["heldout"])
    counts: dict[str, int] = defaultdict(int)
    for trace in traces:
        if trace["id"] in heldout:
            counts[str(trace.get("language") or "unknown")] += 1
    if len(heldout) < 30:
        warnings.append(f"Held-out set has {len(heldout)} examples. Treat the comparison as indicative.")
    for language, count in sorted(counts.items()):
        if count < min_language_n:
            warnings.append(
                f"Held-out {language} has {count} examples, below {min_language_n}. Do not treat that language as passed."
            )
    return warnings
