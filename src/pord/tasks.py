"""Assign traces to one task with simple rules."""

from __future__ import annotations

from typing import Any


def assign_task(traces: list[dict[str, Any]], rules: dict[str, Any]) -> list[dict[str, Any]]:
    selected = []
    for trace in traces:
        if _matches(trace, rules):
            selected.append(trace)
    return selected


def _matches(trace: dict[str, Any], rules: dict[str, Any]) -> bool:
    if not rules:
        return True
    tags = trace.get("tags") or {}
    if "tag" in rules:
        key, expected = rules["tag"].split("=", 1) if "=" in str(rules["tag"]) else (rules["tag"], None)
        if expected is None:
            if key not in tags:
                return False
        elif str(tags.get(key)) != expected:
            return False
    if "prompt_prefix" in rules:
        prefix = str(rules["prompt_prefix"])
        text = "\n".join(message.get("content", "") for message in trace.get("input_messages") or [])
        if not text.startswith(prefix) and prefix not in text:
            return False
    if "model" in rules and str(trace.get("model")) != str(rules["model"]):
        return False
    return True
