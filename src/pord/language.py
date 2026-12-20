"""Local language labels for English, Hindi, and Hinglish.

This is a heuristic, not a validated detector. Every label records the method
and a confidence so a report can say how the label was produced.
"""

from __future__ import annotations

import re

DEVANAGARI = re.compile(r"[\u0900-\u097F]")
LATIN = re.compile(r"[A-Za-z]")

# Common romanised Hindi markers. Presence is evidence of Hinglish, not proof.
HINGLISH_MARKERS = {
    "hai", "hain", "nahi", "nahin", "kya", "kyu", "kyun", "mera", "meri", "mere",
    "mujhe", "aap", "tum", "hum", "kar", "karo", "karna", "raha", "rahi", "rahe",
    "wala", "wali", "bahut", "accha", "acha", "theek", "thik", "yaar", "bhai",
    "matlab", "lekin", "kyunki", "abhi", "kal", "aaj", "paisa", "paise",
    "nahi", "hua", "hui", "gaya", "gayi", "chahiye", "milega",
    "kripya", "dhanyavad", "shukriya", "ji", "haan", "han",
}


def detect_language(text: str) -> dict:
    sample = text or ""
    devanagari = len(DEVANAGARI.findall(sample))
    latin = len(LATIN.findall(sample))
    words = re.findall(r"[A-Za-z]+", sample.lower())
    marker_hits = sum(1 for word in words if word in HINGLISH_MARKERS)

    if devanagari and latin:
        return _label("hinglish", "mixed", 0.72, "devanagari and latin both present")
    if devanagari and not latin:
        return _label("hi", "devanagari", 0.86, "devanagari script")
    if latin and marker_hits >= 2:
        confidence = min(0.9, 0.55 + 0.08 * marker_hits)
        return _label("hinglish", "latin", confidence, f"{marker_hits} romanised Hindi markers")
    if latin and marker_hits == 1 and len(words) <= 8:
        return _label("hinglish", "latin", 0.58, "one romanised Hindi marker in a short text")
    if latin:
        return _label("en", "latin", 0.7, "latin script without Hindi markers")
    return _label("unknown", "unknown", 0.2, "no letters detected")


def _label(language: str, script: str, confidence: float, reason: str) -> dict:
    return {
        "language": language,
        "script": script,
        "language_confidence": round(confidence, 3),
        "language_method": "heuristic-v0",
        "language_reason": reason,
    }


def trace_text(trace: dict) -> str:
    """Language is taken from the user input. System prompts and labels are often English."""
    messages = trace.get("input_messages") or []
    parts = [
        str(message.get("content", ""))
        for message in messages
        if isinstance(message, dict) and message.get("role") == "user"
    ]
    return "\n".join(parts)
