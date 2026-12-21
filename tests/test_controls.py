import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

from pord.evals import score_output
from pord.judge import judge_output
from pord.proxy import choose_route, serve_proxy
from pord.redact import redact_text, redact_trace
from pord.rollout import approve_stage, rollback
from pord.store import write_yaml


def test_redaction_masks_email_and_phone():
    text = redact_text("Write to ada@example.com or 9876543210")
    assert "ada@example.com" not in text
    assert "9876543210" not in text
    trace = redact_trace(
        {
            "input_messages": [{"role": "user", "content": "mail ada@example.com"}],
            "output": "ok",
            "raw": {"secret": "keep out"},
        }
    )
    assert "raw" not in trace
    assert "[email]" in trace["input_messages"][0]["content"]


def test_judge_scores_each_criterion():
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            body = json.dumps(
                {
                    "choices": [
                        {
                            "message": {
                                "content": json.dumps(
                                    {"criteria": [{"id": "covers", "passed": True, "reason": "label is present"}]}
                                )
                            }
                        }
                    ]
                }
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:
            return

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        suite = {
            "judge": {
                "provider": "openai_compatible",
                "base_url": f"http://127.0.0.1:{port}/v1",
                "model": "judge",
            },
            "criteria": [{"id": "covers", "type": "judge", "description": "Names the issue", "must_pass": True, "weight": 1}],
        }
        verdicts = judge_output(
            suite,
            {"input_messages": [{"role": "user", "content": "refund please"}]},
            "refund",
            offline=False,
        )
        scored = score_output("refund", {"id": "t1"}, suite, {}, verdicts)
        assert scored["must_pass"] is True
        assert scored["quality"] == 1
        assert port > 0
    finally:
        server.shutdown()


def test_judge_server_does_not_bind_a_fixed_port():
    source = Path("tests/test_controls.py").read_text(encoding="utf-8")
    judge_test = source.split("def test_judge_scores_each_criterion():", 1)[1].split("def test_", 1)[0]
    assert '("127.0.0.1", 0)' in judge_test
    assert "8791" not in judge_test


def test_rollout_approval_and_rollback(tmp_path: Path):
    path = tmp_path / "rollout.yaml"
    shadow = approve_stage(path, "shadow", "Asha", "report.md")
    assert shadow["stage"] == "shadow"
    canary = approve_stage(path, "canary", "Asha", "shadow log")
    assert canary["traffic_share"] == 0.05
    assert canary["rollback_stage"] == "shadow"
    rolled = rollback(path, "Asha")
    assert rolled["stage"] == "shadow"


def test_proxy_falls_back_on_invalid_output(tmp_path: Path):
    task = tmp_path / "tasks" / "ticket-classification"
    task.mkdir(parents=True)
    write_yaml(
        task / "eval.yaml",
        {"criteria": [{"id": "allowed", "type": "allowed_values", "values": ["billing", "refund", "delivery", "other"]}]},
    )
    write_yaml(
        task / "routes.yaml",
        {
            "baseline": {
                "provider": "local_rules",
                "default_label": "other",
                "rules": {"refund": ["refund"]},
            },
            "candidate": {
                "provider": "local_rules",
                "default_label": "not-a-label",
                "rules": {},
            },
        },
    )
    approve_stage(task / "rollout.yaml", "full", "Asha", "report.md")
    thread = threading.Thread(target=serve_proxy, args=(tmp_path, "ticket-classification", "127.0.0.1", 8792), daemon=True)
    thread.start()
    payload = json.dumps({"messages": [{"role": "user", "content": "please refund"}]}).encode()
    request = Request("http://127.0.0.1:8792/v1/chat/completions", data=payload, method="POST")
    request.add_header("Content-Type", "application/json")
    for _ in range(20):
        try:
            with urlopen(request, timeout=1) as response:
                body = json.loads(response.read().decode())
            break
        except OSError:
            threading.Event().wait(0.05)
    else:
        raise AssertionError("proxy did not start")
    assert body["choices"][0]["message"]["content"] == "refund"
    assert body["pord"]["served"] == "baseline"
    assert body["pord"]["fallback_reason"] == "invalid output"


def test_shadow_keeps_baseline():
    assert choose_route({"stage": "shadow", "traffic_share": 1}, "any") == "baseline"
