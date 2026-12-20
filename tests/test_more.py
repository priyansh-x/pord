from pathlib import Path

from pord.secrets import load_secrets
from pord.split import assert_no_leakage, make_split
from pord.suggest import suggest_evals, suggest_tasks
from pord.workflow import evaluate_candidate


def test_challenge_group_stays_out_of_training():
    traces = []
    for index in range(12):
        traces.append(
            {
                "id": f"t{index}",
                "conversation_id": f"c{index}",
                "language": "en",
                "input_messages": [{"role": "user", "content": f"ticket {index}"}],
                "tags": {"challenge": "true"} if index == 0 else {},
            }
        )
    split = make_split(traces, seed=3)
    assert "t0" in split["splits"]["challenge"]
    assert "t0" not in split["splits"]["train"]
    assert_no_leakage(traces, split)


def test_suggestions_and_secrets(tmp_path: Path):
    traces = [
        {
            "id": "a",
            "tags": {"route": "classify-ticket"},
            "input_messages": [{"role": "user", "content": "refund"}],
            "output": "refund",
        }
    ]
    assert suggest_tasks(traces)[0]["rule"] == "route=classify-ticket"
    suite = suggest_evals(traces)
    assert suite["output_type"] == "label"
    (tmp_path / ".pord-secrets").write_text("PORD_API_KEY=local-only\n", encoding="utf-8")
    loaded = load_secrets(tmp_path)
    assert "PORD_API_KEY" in loaded


def test_cascade_falls_back_to_baseline(tmp_path: Path):
    traces = [
        {
            "id": "t1",
            "language": "en",
            "input_messages": [{"role": "user", "content": "hello"}],
            "output": "other",
            "input_tokens": 4,
            "output_tokens": 1,
            "latency_ms": 10,
        }
    ]
    suite = {
        "version": "v1",
        "criteria": [
            {"id": "allowed", "type": "allowed_values", "values": ["billing", "other"], "must_pass": True, "weight": 1},
            {"id": "label", "type": "label_match", "must_pass": True, "weight": 1},
        ],
    }
    candidate = {
        "id": "cascade",
        "type": "cascade",
        "provider": "local_rules",
        "default_label": "not-a-label",
        "rules": {},
        "model": "local-rules",
    }
    prices = {"usd_inr": 92.23, "models": {"local-rules": {"input_per_million": 0, "output_per_million": 0}}, "gpu": {"hourly_inr": 80, "tokens_per_second": 40, "utilisation_levels": [0.5]}}
    run = evaluate_candidate(traces, ["t1"], candidate, suite, {"t1": "other"}, prices, True, tmp_path)
    assert run["fallback_rate"] == 1
    assert run["rows"][0]["output"] == "other"
