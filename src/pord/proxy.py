"""Thin local proxy: shadow, staged traffic, fallback, and rollback."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from pord.providers import ProviderError, complete
from pord.store import read_yaml, write_jsonl, read_jsonl


def load_rollout(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {
            "stage": "baseline",
            "traffic_share": 0,
            "approvals": [],
            "rollback_stage": "baseline",
        }
    return read_yaml(path)


def choose_route(rollout: dict[str, Any], request_key: str) -> str:
    stage = rollout.get("stage", "baseline")
    if stage in {"baseline", "shadow"}:
        return "baseline"
    share = float(rollout.get("traffic_share") or 0)
    bucket = int(hashlib.sha256(request_key.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "candidate" if bucket < share else "baseline"


def serve_proxy(project: Path, task_id: str, host: str = "127.0.0.1", port: int = 8787) -> None:
    folder = project / "tasks" / task_id
    rollout_path = folder / "rollout.yaml"
    routes = read_yaml(folder / "routes.yaml")
    allowed = set((read_yaml(folder / "eval.yaml").get("allowed_values") or []))
    if not allowed:
        for criterion in read_yaml(folder / "eval.yaml").get("criteria") or []:
            if criterion.get("type") == "allowed_values":
                allowed.update(str(item) for item in criterion.get("values") or [])

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            if self.path != "/v1/chat/completions":
                self.send_error(404)
                return
            if not _same_origin(self):
                self.send_error(403, "Cross-site writes are refused")
                return
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            messages = payload.get("messages") or []
            request_key = json.dumps(messages, sort_keys=True)
            rollout = load_rollout(rollout_path)
            route = choose_route(rollout, request_key)
            baseline = _call(routes["baseline"], messages)
            candidate_result = None
            fallback_reason = None
            served = baseline
            if rollout.get("stage") == "shadow":
                candidate_result = _try_call(routes["candidate"], messages, allowed)
            elif route == "candidate":
                candidate_result = _try_call(routes["candidate"], messages, allowed)
                if candidate_result.get("ok"):
                    served = candidate_result
                else:
                    fallback_reason = candidate_result.get("error")
                    served = baseline
            record = {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "stage": rollout.get("stage"),
                "route": route,
                "served": "candidate" if served is candidate_result else "baseline",
                "fallback_reason": fallback_reason,
                "baseline_output": baseline.get("output"),
                "candidate_output": None if candidate_result is None else candidate_result.get("output"),
                "messages": messages,
            }
            log_path = folder / "proxy.jsonl"
            rows = read_jsonl(log_path) if log_path.exists() else []
            rows.append(record)
            write_jsonl(log_path, rows)
            trace_path = folder / "captured.jsonl"
            captured = read_jsonl(trace_path) if trace_path.exists() else []
            captured.append(
                {
                    "id": f"proxy-{len(captured) + 1}",
                    "input_messages": messages,
                    "output": served.get("output", ""),
                    "model": routes["candidate"].get("model") if record["served"] == "candidate" else routes["baseline"].get("model"),
                    "source": "local-proxy",
                    "stage": record["stage"],
                }
            )
            write_jsonl(trace_path, captured)
            body = json.dumps(
                {
                    "choices": [{"message": {"role": "assistant", "content": served.get("output", "")}}],
                    "pord": {"served": record["served"], "fallback_reason": fallback_reason},
                }
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            return

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Proxy: http://{host}:{port}/v1/chat/completions")
    server.serve_forever()


def _call(route: dict[str, Any], messages: list[dict[str, str]]) -> dict[str, Any]:
    return complete(route, messages, offline=route.get("provider") != "openai_compatible")


def _try_call(route: dict[str, Any], messages: list[dict[str, str]], allowed: set[str]) -> dict[str, Any]:
    try:
        result = complete(route, messages, offline=route.get("provider") != "openai_compatible")
    except ProviderError as exc:
        return {"ok": False, "error": str(exc), "output": ""}
    output = str(result.get("output", "")).strip()
    if allowed and output not in allowed:
        return {"ok": False, "error": "invalid output", "output": output}
    result["ok"] = True
    return result


def _same_origin(handler: BaseHTTPRequestHandler) -> bool:
    site = handler.headers.get("Sec-Fetch-Site")
    return site in (None, "same-origin", "none")
