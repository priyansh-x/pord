"""Import JSONL or CSV logs into the trace schema and keep the original record."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from pord.language import detect_language, trace_text
from pord.store import read_yaml


def load_mapping(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {"fields": {}, "defaults": {}}
    mapping = read_yaml(path)
    mapping.setdefault("fields", {})
    mapping.setdefault("defaults", {})
    return mapping


def import_logs(source: Path, mapping: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    raw_rows = _read_source(source)
    traces: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    for index, raw in enumerate(raw_rows, start=1):
        try:
            traces.append(_normalise(raw, mapping, source, index))
        except ValueError as exc:
            errors.append({"row": index, "error": str(exc), "example": _preview(raw)})
    return traces, errors


def _read_source(source: Path) -> list[dict[str, Any]]:
    if source.suffix.lower() == ".csv":
        with source.open(encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
    if source.suffix.lower() in {".jsonl", ".json"}:
        rows = []
        with source.open(encoding="utf-8") as handle:
            for line_no, line in enumerate(handle, start=1):
                text = line.strip()
                if not text:
                    continue
                row = json.loads(text)
                if not isinstance(row, dict):
                    raise ValueError(f"{source}:{line_no}: expected an object")
                rows.append(row)
        return rows
    raise ValueError("Import supports .jsonl and .csv")


def _normalise(raw: dict[str, Any], mapping: dict[str, Any], source: Path, index: int) -> dict[str, Any]:
    fields = mapping.get("fields") or {}
    defaults = mapping.get("defaults") or {}

    def value(name: str, fallback: Any = None) -> Any:
        key = fields.get(name, name)
        if key in raw and raw[key] not in (None, ""):
            return raw[key]
        if name in defaults:
            return defaults[name]
        return fallback

    messages = _messages(value("input_messages"), value("input"))
    output = value("output")
    recorded_output = output is not None
    if not messages:
        raise ValueError("missing input or input_messages")

    input_tokens = _optional_int(value("input_tokens"))
    output_tokens = _optional_int(value("output_tokens"))
    estimated = False
    if input_tokens is None:
        input_tokens = _estimate_tokens(messages)
        estimated = True
    if output_tokens is None:
        output_tokens = 0 if not recorded_output else max(1, len(str(output)) // 4)
        estimated = True

    if recorded_output:
        output_source = value("output_source", defaults.get("output_source", "frontier_output"))
    else:
        output_source = "no_recorded_output"

    trace = {
        "id": str(value("id") or f"{source.stem}-{index}"),
        "timestamp": value("timestamp"),
        "provider": value("provider", "unknown"),
        "model": value("model", "unknown"),
        "input_messages": messages,
        "output": "" if not recorded_output else str(output),
        "recorded_output": recorded_output,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "tokens_estimated": estimated,
        "cost_original": _optional_float(value("cost_original")),
        "currency": value("currency", "USD"),
        "latency_ms": _optional_float(value("latency_ms")),
        "status": value("status", "ok"),
        "tags": _tags(raw, mapping, value("tags")),
        "conversation_id": value("conversation_id"),
        "session_id": value("session_id"),
        "user_id": value("user_id"),
        "feedback": value("feedback"),
        "reference": value("reference"),
        "output_source": output_source,
        "source_file": str(source),
        "source_row": index,
        "raw": raw,
    }
    imported_language = value("language")
    if imported_language:
        trace["language"] = str(imported_language)
        trace["script"] = str(value("script", "unknown"))
        trace["language_confidence"] = float(value("language_confidence", 1.0) or 1.0)
        trace["language_method"] = str(value("language_method", "imported"))
        trace["language_reason"] = str(value("language_reason", "language supplied with the row"))
    else:
        trace.update(detect_language(trace_text(trace)))
    return trace


def _tags(raw: dict[str, Any], mapping: dict[str, Any], existing: Any) -> dict[str, Any]:
    tags = dict(existing) if isinstance(existing, dict) else {}
    for tag_name, field in (mapping.get("tags") or {}).items():
        if field in raw and raw[field] not in (None, ""):
            tags[tag_name] = raw[field]
    return tags


def _messages(messages: Any, prompt: Any) -> list[dict[str, str]]:
    if isinstance(messages, str):
        messages = json.loads(messages)
    if isinstance(messages, list) and messages:
        normalised = []
        for item in messages:
            if not isinstance(item, dict) or "content" not in item:
                raise ValueError("input_messages must be a list of role/content objects")
            normalised.append({"role": str(item.get("role", "user")), "content": str(item["content"])})
        return normalised
    if prompt:
        return [{"role": "user", "content": str(prompt)}]
    return []


def _estimate_tokens(messages: list[dict[str, str]]) -> int:
    chars = sum(len(message["content"]) for message in messages)
    return max(1, chars // 4)


def _optional_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    return int(float(value))


def _optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    return float(value)


def has_recorded_output(trace: dict[str, Any]) -> bool:
    if "recorded_output" in trace:
        return bool(trace["recorded_output"])
    return trace.get("output") not in (None, "")


def traces_changed_for_task(task_traces: list[dict[str, Any]], imported: list[dict[str, Any]]) -> bool:
    by_id = {str(trace.get("id")): trace for trace in imported}
    for old in task_traces:
        new = by_id.get(str(old.get("id")))
        if new is None or _task_trace_fingerprint(old) != _task_trace_fingerprint(new):
            return True
    return False


def _task_trace_fingerprint(trace: dict[str, Any]) -> tuple[Any, ...]:
    return (
        trace.get("input_messages"),
        trace.get("output"),
        has_recorded_output(trace),
        trace.get("model"),
        trace.get("tags"),
        trace.get("conversation_id"),
        trace.get("language"),
        trace.get("output_source"),
        trace.get("reference"),
    )


def _preview(raw: dict[str, Any]) -> dict[str, Any]:
    preview = {}
    for key, value in list(raw.items())[:6]:
        text = str(value)
        preview[key] = text[:120]
    return preview
