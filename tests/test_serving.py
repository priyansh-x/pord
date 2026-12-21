from pathlib import Path

from pord.serving import apply_measured_throughput, missing_throughput_fields
from pord.workflow import write_report


def _gpu_run(**extra):
    run = {
        "candidate_id": "local",
        "utilisation": 0.5,
        "cost_inr_per_thousand": {"primary": 35.5556, "method": "gpu", "by_utilisation": {"0.5": 35.5556}},
    }
    run.update(extra)
    return run


def test_missing_throughput_keeps_the_table_cost():
    run = _gpu_run(
        measured_throughput={
            "requests_per_second": 4,
            "batch_size": 1,
            "hardware": "startup L4",
        }
    )
    updated = apply_measured_throughput(run)
    assert updated["primary"] == 35.5556
    assert updated["method"] == "gpu"
    assert "hourly_inr" in updated["measured_throughput"]["missing"]
    assert "price_source" in updated["measured_throughput"]["missing"]
    assert missing_throughput_fields(run["measured_throughput"]) == ["hourly_inr", "price_source"]


def test_colab_throughput_stays_a_note():
    run = _gpu_run(
        measured_throughput={
            "requests_per_second": 8,
            "batch_size": 8,
            "hardware": "Colab Tesla T4",
            "hourly_inr": 80,
            "price_source": "default table",
            "serving_setup": "startup",
        }
    )
    updated = apply_measured_throughput(run)
    assert updated["primary"] == 35.5556
    assert updated["method"] == "gpu"
    assert updated["measured_throughput"]["primary"] == 5.5556
    assert "note" in updated["measured_throughput"]["note"].lower() or "Colab" in updated["measured_throughput"]["note"]


def test_startup_serving_throughput_replaces_the_decision_cost():
    run = _gpu_run(
        measured_throughput={
            "requests_per_second": 4,
            "batch_size": 1,
            "hardware": "startup L4",
            "hourly_inr": 80,
            "price_source": "startup GPU invoice",
            "serving_setup": "startup",
        }
    )
    updated = apply_measured_throughput(run)
    assert updated["method"] == "measured_throughput"
    assert updated["primary"] == 11.1111
    assert updated["table_primary"] == 35.5556


def test_report_shows_throughput_beside_the_table_cost(tmp_path: Path):
    payload = {
        "task_id": "demo",
        "eval_version": "v1",
        "heldout_n": 2,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
        "baseline_tuned": "yes",
        "recommendation": {"summary": "Do not switch.", "candidates": []},
        "runs": [
            {
                "candidate_id": "local",
                "quality": {"mean": 0.5, "low": 0.4, "high": 0.6},
                "n": 2,
                "must_pass_rate": 0.5,
                "cost_inr_per_thousand": {
                    "primary": 35.5556,
                    "method": "gpu",
                    "measured_throughput": {
                        "requests_per_second": 8,
                        "batch_size": 8,
                        "hardware": "Colab Tesla T4",
                        "hourly_inr": 80,
                        "price_source": "default table",
                        "primary": 5.5556,
                        "note": "This is a note. A Colab or Kaggle batched pass does not replace the decision cost.",
                    },
                },
                "latency_ms": {"p50": 10, "p95": 12},
                "quality_by_language": {"en": {"mean": 0.5, "n": 2, "low": 0.4, "high": 0.6}},
            }
        ],
    }
    write_report(tmp_path / "report.md", tmp_path / "report.html", payload, False)
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "measured throughput" in text
    assert "Colab Tesla T4" in text
    assert "INR 5.5556/1k" in text
    assert "cost INR 35.5556/1k" in text


def test_pilot_docs_describe_measured_throughput():
    text = Path("docs/pilot.md").read_text(encoding="utf-8")
    assert "measured_throughput" in text
    assert "serving_setup: startup" in text
    assert "Colab" in text
    assert "\u2014" not in text
