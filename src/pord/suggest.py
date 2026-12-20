"""Local suggestions. These are starting points for a person to confirm."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any


def suggest_tasks(traces: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for trace in traces:
        tags = trace.get("tags") or {}
        if tags.get("route"):
            key = f"route={tags['route']}"
        else:
            system = next(
                (message.get("content", "") for message in trace.get("input_messages") or [] if message.get("role") == "system"),
                "",
            )
            key = "prompt:" + " ".join(system.split()[:8]) if system else "unassigned"
        groups[key].append(trace["id"])
    suggestions = []
    for key, ids in sorted(groups.items(), key=lambda item: (-len(item[1]), item[0])):
        suggestions.append({"rule": key, "traces": len(ids), "example_ids": ids[:3]})
    return suggestions


def suggest_evals(traces: list[dict[str, Any]]) -> dict[str, Any]:
    outputs = [str(trace.get("output", "")).strip() for trace in traces if str(trace.get("output", "")).strip()]
    unique = sorted(set(outputs))
    short_labels = outputs and all(len(item) <= 40 and "\n" not in item for item in outputs) and len(unique) <= 20
    if short_labels:
        return {
            "version": "suggested-v1",
            "output_type": "label",
            "tolerance": 0.02,
            "min_language_n": 20,
            "criteria": [
                {
                    "id": "allowed",
                    "type": "allowed_values",
                    "values": unique,
                    "must_pass": True,
                    "weight": 1,
                    "description": "Output must be one of the labels seen in the logs.",
                },
                {
                    "id": "label",
                    "type": "label_match",
                    "must_pass": True,
                    "weight": 3,
                    "description": "Output must match the human label.",
                },
            ],
            "note": "Confirm these labels. Log outputs are not automatically the truth.",
        }
    lengths = [len(item) for item in outputs] or [0]
    return {
        "version": "suggested-v1",
        "output_type": "text",
        "tolerance": 0.02,
        "min_language_n": 20,
        "criteria": [
            {
                "id": "length",
                "type": "max_length",
                "value": max(lengths),
                "must_pass": True,
                "weight": 1,
                "description": "Stay within the longest output seen in the sample.",
            },
            {
                "id": "quality",
                "type": "judge",
                "must_pass": False,
                "weight": 3,
                "description": "A person or judge checks whether the answer does the task.",
            },
        ],
        "note": "Add a judge model before using the judge criterion. Confirm the length limit.",
        "sample_outputs": Counter(outputs).most_common(5),
    }
