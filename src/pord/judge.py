"""Rubric judging. The judge returns a verdict per criterion, not one overall score."""

from __future__ import annotations

import json
from typing import Any

from pord.providers import ProviderError, complete


def judge_output(
    suite: dict[str, Any],
    trace: dict[str, Any],
    output: str,
    offline: bool,
) -> dict[str, dict[str, Any]]:
    criteria = [item for item in suite.get("criteria") or [] if item.get("type") == "judge"]
    if not criteria:
        return {}
    config = suite.get("judge") or {}
    if not config:
        raise ProviderError("Eval suite has judge criteria but no judge configuration")
    prompt = _prompt(criteria, trace, output)
    candidate = {
        "provider": config.get("provider", "openai_compatible"),
        "base_url": config.get("base_url"),
        "model": config.get("model"),
        "api_key_env": config.get("api_key_env", "PORD_JUDGE_API_KEY"),
        "temperature": 0,
        "timeout_s": config.get("timeout_s", 60),
    }
    if config.get("provider") == "local_rules":
        raise ProviderError("A judge must be a model endpoint, not a label rule set")
    result = complete(candidate, [{"role": "user", "content": prompt}], offline=offline)
    return _parse(result["output"], criteria)


def _prompt(criteria: list[dict[str, Any]], trace: dict[str, Any], output: str) -> str:
    rubric = "\n".join(f"- {item['id']}: {item.get('description', item.get('name', item['id']))}" for item in criteria)
    user_text = "\n".join(
        message.get("content", "") for message in trace.get("input_messages") or [] if message.get("role") == "user"
    )
    return (
        "Score the candidate output against each rubric item. "
        "Return JSON only, with this shape: "
        '{"criteria":[{"id":"...","passed":true,"reason":"..."}]}.\n'
        "Judge only the listed criteria. Do not add an overall score.\n\n"
        f"Rubric:\n{rubric}\n\n"
        f"User input:\n{user_text}\n\n"
        f"Candidate output:\n{output}\n"
    )


def _parse(raw: str, criteria: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    text = raw.strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text.split("\n", 1)[-1]
    try:
        payload = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ProviderError("Judge did not return JSON") from exc
    verdicts = {}
    for item in payload.get("criteria") or []:
        verdicts[str(item.get("id"))] = {
            "passed": bool(item.get("passed")),
            "reason": str(item.get("reason", "")),
        }
    missing = [item["id"] for item in criteria if item["id"] not in verdicts]
    if missing:
        raise ProviderError(f"Judge omitted criteria: {', '.join(missing)}")
    return verdicts


def agreement(judge_passed: list[bool], human_passed: list[bool]) -> float | None:
    if not judge_passed or len(judge_passed) != len(human_passed):
        return None
    matches = sum(1 for judge, human in zip(judge_passed, human_passed) if judge == human)
    return matches / len(judge_passed)


def agreement_report(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare judge pass/fail with the human label on the same examples."""
    if not rows:
        return {"available": False, "note": "No judged examples with human labels."}
    overall = agreement([bool(row["judge_passed"]) for row in rows], [bool(row["human_passed"]) for row in rows])
    by_language: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_language.setdefault(str(row.get("language") or "unknown"), []).append(row)
    return {
        "available": True,
        "n": len(rows),
        "agreement": None if overall is None else round(overall, 4),
        "by_language": {
            language: {
                "n": len(group),
                "agreement": round(
                    agreement(
                        [bool(item["judge_passed"]) for item in group],
                        [bool(item["human_passed"]) for item in group],
                    )
                    or 0.0,
                    4,
                ),
            }
            for language, group in sorted(by_language.items())
        },
    }
