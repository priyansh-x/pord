"""Candidate backends. Network is used only by an explicitly configured endpoint."""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any

_LOCAL_MODELS: dict[str, tuple[Any, Any]] = {}


class ProviderError(RuntimeError):
    pass


def complete(candidate: dict[str, Any], messages: list[dict[str, str]], offline: bool) -> dict[str, Any]:
    kind = candidate.get("provider", "recorded")
    started = time.perf_counter()
    input_tokens = None
    output_tokens = None
    if kind == "recorded":
        raise ProviderError("recorded candidates use stored outputs and do not generate")
    if kind == "local_rules":
        output = _local_rules(candidate, messages)
        location = "local"
    elif kind == "openai_compatible":
        if offline:
            raise ProviderError("Offline mode refused a network candidate call")
        generated = _openai_compatible(candidate, messages)
        output = generated["output"]
        location = candidate.get("base_url", "configured endpoint")
        input_tokens = generated.get("input_tokens")
        output_tokens = generated.get("output_tokens")
    elif kind == "local_hf":
        if offline and not candidate.get("local_files_only", True):
            raise ProviderError("Offline mode refused a model download")
        output = _local_hf(candidate, messages)
        location = "local model " + str(candidate.get("model"))
        input_tokens = None
        output_tokens = None
    else:
        raise ProviderError(f"Unknown provider {kind}")
    output = extract_allowed_label(output, candidate.get("allowed_values"))
    latency_ms = (time.perf_counter() - started) * 1000
    interval = float(candidate.get("min_interval_s") or 0)
    if interval > 0 and kind == "openai_compatible":
        time.sleep(interval)
    return {
        "output": output,
        "latency_ms": latency_ms,
        "data_location": location,
        "input_tokens": input_tokens or max(1, sum(len(message["content"]) for message in messages) // 4),
        "output_tokens": output_tokens or max(1, len(output) // 4),
    }


def _local_rules(candidate: dict[str, Any], messages: list[dict[str, str]]) -> str:
    text = "\n".join(message["content"] for message in messages).lower()
    rules = candidate.get("rules") or {}
    for label, needles in rules.items():
        if any(str(needle).lower() in text for needle in needles):
            return str(label)
    return str(candidate.get("default_label", "other"))


def _openai_compatible(candidate: dict[str, Any], messages: list[dict[str, str]]) -> dict[str, Any]:
    base_url = str(candidate["base_url"]).rstrip("/")
    api_key_env = candidate.get("api_key_env", "PORD_API_KEY")
    api_key = os.environ.get(api_key_env, "")
    payload: dict[str, Any] = {
        "model": candidate["model"],
        "messages": _with_prompt(candidate, messages),
        "temperature": candidate.get("temperature", 0),
    }
    if candidate.get("response_format"):
        payload["response_format"] = candidate["response_format"]
    if candidate.get("max_tokens") is not None:
        payload["max_tokens"] = candidate["max_tokens"]
    if candidate.get("reasoning_effort"):
        payload["reasoning_effort"] = candidate["reasoning_effort"]
    attempts = int(candidate.get("retries", 6))
    last_error = "Candidate call failed"
    for attempt in range(attempts):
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
            with urllib.request.urlopen(request, timeout=float(candidate.get("timeout_s", 90))) as response:
                body = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            last_error = f"Candidate call failed: HTTP {exc.code}"
            daily_quota = "per day" in detail.lower() or "requests per day" in detail.lower()
            if daily_quota or exc.code not in {429, 500, 503} or attempt == attempts - 1:
                raise ProviderError(last_error + (f" {detail}" if detail else "")) from exc
            time.sleep(min(30, 2 ** attempt))
        except urllib.error.URLError as exc:
            last_error = f"Candidate call failed: {exc.reason}"
            if attempt == attempts - 1:
                raise ProviderError(last_error) from exc
            time.sleep(min(30, 2 ** attempt))
    else:
        raise ProviderError(last_error)
    try:
        content = body["choices"][0]["message"]["content"]
        output = "" if content is None else str(content).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("Endpoint response did not contain a chat completion") from exc
    usage = body.get("usage") or {}
    input_tokens = _optional_int(usage.get("prompt_tokens"))
    output_tokens = _optional_int(usage.get("completion_tokens"))
    total_tokens = _optional_int(usage.get("total_tokens"))
    if total_tokens is not None and input_tokens is not None:
        output_tokens = max(output_tokens or 0, total_tokens - input_tokens)
    return {"output": output, "input_tokens": input_tokens, "output_tokens": output_tokens}


def extract_allowed_label(output: str, allowed: Any) -> str:
    text = (output or "").strip()
    if not allowed:
        return text
    values = [str(item) for item in allowed]
    lowered = text.lower().strip("`\"' ")
    for value in values:
        if lowered == value.lower():
            return value
    hits = [value for value in values if value.lower() in lowered]
    if len(hits) == 1:
        return hits[0]
    return text


def _local_hf(candidate: dict[str, Any], messages: list[dict[str, str]]) -> str:
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise ProviderError("Local model candidates need the optional train packages.") from exc
    model_id = str(candidate["model"])
    adapter = candidate.get("adapter")
    cache_key = f"{model_id}|{adapter or ''}"
    if cache_key not in _LOCAL_MODELS:
        tokenizer = AutoTokenizer.from_pretrained(model_id)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        load_kwargs = {}
        dtype_name = candidate.get("dtype")
        if dtype_name:
            load_kwargs["dtype"] = getattr(torch, str(dtype_name))
        model = AutoModelForCausalLM.from_pretrained(model_id, **load_kwargs)
        if adapter:
            from peft import PeftModel

            model = PeftModel.from_pretrained(model, str(adapter))
        model.eval()
        _LOCAL_MODELS[cache_key] = (tokenizer, model)
    tokenizer, model = _LOCAL_MODELS[cache_key]
    prompted = _with_prompt(candidate, messages)
    if getattr(tokenizer, "chat_template", None):
        prompt = tokenizer.apply_chat_template(prompted, tokenize=False, add_generation_prompt=True)
    else:
        prompt = "\n".join(message["content"] for message in prompted)
    encoded = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=int(candidate.get("max_input_tokens", 512)))
    with torch.no_grad():
        generated = model.generate(
            **encoded,
            max_new_tokens=int(candidate.get("max_new_tokens", 16)),
            do_sample=False,
            pad_token_id=tokenizer.pad_token_id,
        )
    new_tokens = generated[0][encoded["input_ids"].shape[1] :]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()


def _optional_int(value: Any) -> int | None:
    if value in (None, ""):
        return None
    return int(value)


def _with_prompt(candidate: dict[str, Any], messages: list[dict[str, str]]) -> list[dict[str, str]]:
    prompt = candidate.get("system_prompt")
    if not prompt:
        return messages
    return [{"role": "system", "content": str(prompt)}, *[m for m in messages if m.get("role") != "system"]]
