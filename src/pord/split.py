"""Grouped, seeded, language-aware splits. Held-out examples are never used for training."""

from __future__ import annotations

import hashlib
import math
import random
from collections import defaultdict
from typing import Any


def group_key(trace: dict[str, Any]) -> str:
    if trace.get("conversation_id"):
        return f"conversation:{trace['conversation_id']}"
    if trace.get("session_id"):
        return f"session:{trace['session_id']}"
    if trace.get("user_id"):
        return f"user:{trace['user_id']}"
    return f"input:{_digest(_normalised(trace))}"


def assign_groups(traces: list[dict[str, Any]], near_duplicate: float = 0.9) -> dict[str, str]:
    """Keep a conversation together, and keep near-duplicate inputs in that same group."""
    parent = {trace["id"]: trace["id"] for trace in traces}

    def find(trace_id: str) -> str:
        while parent[trace_id] != trace_id:
            parent[trace_id] = parent[parent[trace_id]]
            trace_id = parent[trace_id]
        return trace_id

    def union(left: str, right: str) -> None:
        root_left, root_right = find(left), find(right)
        if root_left != root_right:
            parent[root_right] = root_left

    by_key: dict[str, list[str]] = defaultdict(list)
    for trace in traces:
        by_key[group_key(trace)].append(trace["id"])
    for members in by_key.values():
        for other in members[1:]:
            union(members[0], other)

    representatives = []
    seen_roots = set()
    by_id = {trace["id"]: trace for trace in traces}
    for trace in traces:
        root = find(trace["id"])
        if root in seen_roots:
            continue
        seen_roots.add(root)
        representatives.append(trace["id"])
    token_sets = {
        trace_id: set(_normalised(by_id[trace_id]).split())
        for trace_id in representatives
    }
    for left_id, right_id in _near_duplicate_pairs(representatives, token_sets, near_duplicate):
        union(left_id, right_id)

    groups = {}
    for trace in traces:
        root = find(trace["id"])
        groups[trace["id"]] = group_key(by_id[root])
    return groups


def _near_duplicate_pairs(
    trace_ids: list[str],
    token_sets: dict[str, set[str]],
    threshold: float,
) -> list[tuple[str, str]]:
    """Return near-duplicate pairs. Prefix filtering keeps the same pairs as a full comparison."""
    frequency: dict[str, int] = defaultdict(int)
    for tokens in token_sets.values():
        for token in tokens:
            frequency[token] += 1
    order = sorted(frequency, key=lambda token: (frequency[token], token))
    rank = {token: index for index, token in enumerate(order)}
    prefixes: dict[str, list[str]] = {}
    index: dict[str, list[str]] = defaultdict(list)
    for trace_id in trace_ids:
        tokens = token_sets[trace_id]
        if not tokens:
            prefixes[trace_id] = []
            continue
        ordered = sorted(tokens, key=lambda token: rank[token])
        prefix_len = len(ordered) - math.ceil(threshold * len(ordered)) + 1
        prefix = ordered[: max(prefix_len, 1)]
        prefixes[trace_id] = prefix
        for token in prefix:
            index[token].append(trace_id)
    pairs = []
    seen: set[tuple[str, str]] = set()
    position = {trace_id: index for index, trace_id in enumerate(trace_ids)}
    for left_id in trace_ids:
        left_tokens = token_sets[left_id]
        if not left_tokens:
            continue
        candidates = set()
        for token in prefixes[left_id]:
            candidates.update(index[token])
        for right_id in candidates:
            if position[right_id] <= position[left_id]:
                continue
            pair = (left_id, right_id)
            if pair in seen:
                continue
            seen.add(pair)
            right_tokens = token_sets[right_id]
            if not right_tokens:
                continue
            overlap = len(left_tokens & right_tokens) / len(left_tokens | right_tokens)
            if overlap >= threshold:
                pairs.append(pair)
    return pairs


def _normalised(trace: dict[str, Any]) -> str:
    messages = trace.get("input_messages") or []
    user_messages = [message for message in messages if message.get("role") == "user"]
    chosen = user_messages or messages
    text = " ".join(message.get("content", "") for message in chosen)
    return " ".join(text.lower().split())


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def make_split(
    traces: list[dict[str, Any]],
    seed: int = 7,
    train_ratio: float = 0.6,
    validation_ratio: float = 0.2,
    min_language_n: int = 20,
    time_ordered: bool = False,
) -> dict[str, Any]:
    assigned = assign_groups(traces)
    challenge_groups = {
        assigned[trace["id"]]
        for trace in traces
        if str((trace.get("tags") or {}).get("challenge", "")).lower() in {"1", "true", "yes"}
    }
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for trace in traces:
        if assigned[trace["id"]] in challenge_groups:
            continue
        groups[assigned[trace["id"]]].append(trace)

    by_language: dict[str, list[str]] = defaultdict(list)
    for key, members in groups.items():
        language = _majority_language(members)
        by_language[language].append(key)

    rng = random.Random(seed)
    assignment: dict[str, str] = {}
    for language, keys in by_language.items():
        keys = list(keys)
        if time_ordered:
            keys.sort(key=lambda key: (_group_time(groups[key]), key))
        else:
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
            if time_ordered:
                # Later groups become the held-out set, so the comparison can show drift.
                if index >= n_train + n_val:
                    assignment[key] = "heldout"
                elif index >= n_train:
                    assignment[key] = "validation"
                else:
                    assignment[key] = "train"
            elif index < n_train:
                assignment[key] = "train"
            elif index < n_train + n_val:
                assignment[key] = "validation"
            else:
                assignment[key] = "heldout"

    splits = {"train": [], "validation": [], "heldout": [], "challenge": []}
    for trace in traces:
        key = assigned[trace["id"]]
        if key in challenge_groups:
            splits["challenge"].append(trace["id"])
        else:
            splits[assignment[key]].append(trace["id"])

    warnings = _warnings(traces, splits, min_language_n)
    if time_ordered:
        warnings.append("Held-out groups are the latest groups by timestamp, within each language.")
    return {
        "seed": seed,
        "train_ratio": train_ratio,
        "validation_ratio": validation_ratio,
        "time_ordered": time_ordered,
        "grouping": "conversation, session, or user id, otherwise normalised input text, with near-duplicate inputs kept together",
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
    id_to_group = assign_groups(traces)
    seen: dict[str, str] = {}
    for split_name, ids in split["splits"].items():
        for trace_id in ids:
            key = id_to_group[trace_id]
            if key in seen and seen[key] != split_name:
                raise ValueError(f"Group {key} leaked across {seen[key]} and {split_name}")
            seen[key] = split_name


def _group_time(members: list[dict[str, Any]]) -> str:
    stamps = [str(trace.get("timestamp") or "") for trace in members]
    return max(stamps) if stamps else ""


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
    validation = set(splits.get("validation") or [])
    if len(validation) < min_language_n:
        warnings.append(
            f"Validation set has {len(validation)} examples, below {min_language_n}. Checkpoint choice will be weak."
        )
    validation_languages: dict[str, int] = defaultdict(int)
    for trace in traces:
        if trace["id"] in validation:
            validation_languages[str(trace.get("language") or "unknown")] += 1
    for language, count in sorted(validation_languages.items()):
        if count < min_language_n:
            warnings.append(
                f"Validation {language} has {count} examples, below {min_language_n}. Do not choose a checkpoint from that language alone."
            )
    for language, count in sorted(counts.items()):
        if count < min_language_n:
            warnings.append(
                f"Held-out {language} has {count} examples, below {min_language_n}. Do not treat that language as passed."
            )
    return warnings
