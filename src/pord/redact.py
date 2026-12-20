"""Best-effort redaction. Automatic redaction is incomplete and must be reviewed."""

from __future__ import annotations

import re

PATTERNS = [
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), "[email]"),
    (re.compile(r"\b(?:\+91[\s-]?)?[6-9]\d{9}\b"), "[phone]"),
    (re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b"), "[id]"),
    (re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"), "[id]"),
]


def redact_text(text: str) -> str:
    redacted = text
    for pattern, replacement in PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


def redact_trace(trace: dict) -> dict:
    redacted = dict(trace)
    messages = []
    for message in trace.get("input_messages") or []:
        messages.append({**message, "content": redact_text(str(message.get("content", "")))})
    redacted["input_messages"] = messages
    redacted["output"] = redact_text(str(trace.get("output", "")))
    redacted["redacted"] = True
    redacted.pop("raw", None)
    return redacted
