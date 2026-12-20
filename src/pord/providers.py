"""Candidate backends. Network is used only by an explicitly configured endpoint."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any


class ProviderError(RuntimeError):
    pass


def complete(candidate: dict[str, Any], messages: list[dict[str, str]], offline: bool) -> dict[str, Any]:
    kind = candidate.get("provider", "recorded")
    started = time.perf_counter()
    if kind == "recorded":
        raise ProviderError("recorded candidates use stored outputs and do not generate")
    if kind == "local_rules":
        output = _local_rules(candidate, messages)
        location = "local"
    elif kind == "openai_compatible":
        if offline:
            raise ProviderError("Offline mode refused a network candidate call")
        output = _openai_compatible(candidate, messages)
        location = candidate.get("base_url", "configured endpoint")
    else:
        raise ProviderError(f"Unknown provider {kind}")
    latency_ms = (time.perf_counter() - started) * 1000
    return {
        "output": output,
        "latency_ms": latency_ms,
        "data_location": location,
        "input_tokens": max(1, sum(len(message["content"]) for message in messages) // 4),
        "output_tokens": max(1, len(output) // 4),
    }


def _local_rules(candidate: dict[str, Any], messages: list[dict[str, str]]) -> str:
    text = "\n".join(message["content"] for message in messages).lower()
    rules = candidate.get("rules") or {}
    for label, needles in rules.items():
        if any(str(needle).lower() in text for needle in needles):
            return str(label)
    return str(candidate.get("default_label", "other"))


def _openai_compatible(candidate: dict[str, Any], messages: list[dict[str, str]]) -> str:
    base_url = str(candidate["base_url"]).rstrip("/")
    api_key_env = candidate.get("api_key_env", "PORD_API_KEY")
    api_key = os.environ.get(api_key_env, "")
    payload = {
        "model": candidate["model"],
        "messages": _with_prompt(candidate, messages),
        "temperature": candidate.get("temperature", 0),
    }
    if candidate.get("response_format"):
        payload["response_format"] = candidate["response_format"]
    if candidate.get("max_tokens") is not None:
        payload["max_tokens"] = candidate["max_tokens"]
    request = urllib.request.Request(
        base_url + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            **({"Authorization": f"Bearer {api_key}"} if api_key else {}),
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=float(candidate.get("timeout_s", 60))) as response:
            body = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise ProviderError(f"Candidate call failed: {exc}") from exc
    try:
        return str(body["choices"][0]["message"]["content"]).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("Endpoint response did not contain a chat completion") from exc


def _with_prompt(candidate: dict[str, Any], messages: list[dict[str, str]]) -> list[dict[str, str]]:
    prompt = candidate.get("system_prompt")
    if not prompt:
        return messages
    return [{"role": "system", "content": str(prompt)}, *[m for m in messages if m.get("role") != "system"]]
