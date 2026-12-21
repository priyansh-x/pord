from pathlib import Path

from pord.workflow import evaluate_imported, summarise_run, write_report


def test_summarise_run_counts_rows_that_have_latency():
    prices = {
        "usd_inr": 92.23,
        "models": {"local-rules": {"input_per_million": 0, "output_per_million": 0}},
        "gpu": {"hourly_inr": 80, "tokens_per_second": 40, "utilisation_levels": [0.5]},
    }
    rows = [
        {"quality": 1.0, "must_pass": True, "language": "en", "latency_ms": 10, "output": "refund", "label": "refund"},
        {"quality": 1.0, "must_pass": True, "language": "en", "latency_ms": 20, "output": "refund", "label": "refund"},
        {"quality": 1.0, "must_pass": True, "language": "en", "latency_ms": None, "output": "refund", "label": "refund"},
    ]
    summary = summarise_run({"id": "gpu-run", "provider": "local_rules", "price_model": "local-rules"}, rows, prices)
    assert summary["latency_ms"]["n"] == 2
    assert summary["latency_ms"]["n_rows"] == 3
    assert summary["latency_ms"]["p50"] is not None
    assert summary["latency_ms"]["p95"] is not None


def test_imported_partial_latency_is_not_filled_in():
    traces = [
        {"id": "t1", "language": "en", "input_messages": [{"role": "user", "content": "refund please"}], "output": "refund"},
        {"id": "t2", "language": "en", "input_messages": [{"role": "user", "content": "bill please"}], "output": "billing"},
        {"id": "t3", "language": "en", "input_messages": [{"role": "user", "content": "late package"}], "output": "delivery"},
    ]
    suite = {
        "version": "v1",
        "criteria": [
            {"id": "label", "type": "label_match", "must_pass": True, "weight": 1},
        ],
    }
    candidate = {
        "id": "gpu-run",
        "type": "existing_model",
        "hosting": "self_hosted",
        "serving_hardware": "Colab Tesla T4",
        "cost_basis": "table",
    }
    prices = {
        "usd_inr": 92.23,
        "gpu": {"hourly_inr": 80, "tokens_per_second": 40, "utilisation_levels": [0.5]},
    }
    run = evaluate_imported(
        traces,
        ["t1", "t2", "t3"],
        {
            "t1": {"output": "refund", "latency_ms": 100},
            "t2": {"output": "billing"},
            "t3": {"output": "delivery", "latency_ms": 300},
        },
        candidate,
        suite,
        {"t1": "refund", "t2": "billing", "t3": "delivery"},
        prices,
    )
    assert run["latency_ms"]["n"] == 2
    assert run["latency_ms"]["n_rows"] == 3
    assert run["latency_ms"]["hardware"] == "Colab Tesla T4"
    assert run["rows"][1]["latency_ms"] is None


def test_report_prints_p95_and_partial_latency_count(tmp_path: Path):
    payload = {
        "task_id": "demo",
        "eval_version": "v1",
        "heldout_n": 5948,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
        "baseline_tuned": "yes",
        "recommendation": {"summary": "Do not switch.", "candidates": []},
        "runs": [
            {
                "candidate_id": "gpu-run",
                "quality": {"mean": 0.5, "low": 0.4, "high": 0.6},
                "n": 5948,
                "must_pass_rate": 0.5,
                "cost_inr_per_thousand": {"primary": 35.5556},
                "latency_ms": {
                    "p50": 120,
                    "p95": 400,
                    "n": 600,
                    "n_rows": 5948,
                    "hardware": "Colab Tesla T4",
                },
                "quality_by_language": {"en": {"mean": 0.5, "n": 2, "low": 0.4, "high": 0.6}},
            },
            {
                "candidate_id": "untimed",
                "quality": {"mean": 0.5, "low": 0.4, "high": 0.6},
                "n": 2,
                "must_pass_rate": 0.5,
                "cost_inr_per_thousand": {"primary": 1},
                "latency_ms": {"p50": None, "p95": None, "n": 0, "n_rows": 2},
                "quality_by_language": {"en": {"mean": 0.5, "n": 2, "low": 0.4, "high": 0.6}},
            },
        ],
    }
    write_report(tmp_path / "report.md", tmp_path / "report.html", payload, False)
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "latency p50 120 ms, p95 400 ms (percentiles from 600 of 5948 rows) on Colab Tesla T4" in text
    assert "latency not recorded" in text
    assert "estimated" not in text.lower()
