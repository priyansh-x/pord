import json
from pathlib import Path

from typer.testing import CliRunner

from pord.cli import _baseline_cost_note, app
from pord.importer import has_recorded_output, import_logs, traces_changed_for_task
from pord.provenance import label_gate
from pord.workflow import write_report


runner = CliRunner()


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


def _init_project(tmp_path: Path) -> Path:
    project = tmp_path / "pilot"
    result = runner.invoke(app, ["init", str(project), "--name", "pilot"])
    assert result.exit_code == 0, result.output
    return project


def test_import_allows_input_without_output(tmp_path: Path):
    source = tmp_path / "logs.jsonl"
    _write_jsonl(
        source,
        [
            {"id": "with-output", "text": "Please refund the payment.", "answer": "refund", "model": "gpt-4.1-mini"},
            {"id": "input-only", "text": "Mera refund abhi tak nahi aaya", "model": "gpt-4.1-mini"},
        ],
    )
    traces, errors = import_logs(
        source,
        {"fields": {"id": "id", "input": "text", "output": "answer", "model": "model"}, "defaults": {}},
    )
    assert errors == []
    assert len(traces) == 2
    assert traces[0]["recorded_output"] is True
    assert traces[0]["output"] == "refund"
    assert traces[1]["recorded_output"] is False
    assert traces[1]["output"] == ""
    assert traces[1]["output_source"] == "no_recorded_output"
    assert has_recorded_output(traces[1]) is False


def test_baseline_without_config_refuses_missing_recorded_outputs(tmp_path: Path):
    project = _init_project(tmp_path)
    source = project / "logs.jsonl"
    _write_jsonl(
        source,
        [{"id": f"t{index}", "text": f"ticket {index} about refund", "route": "classify"} for index in range(12)],
    )
    mapping = project / "mapping.yaml"
    mapping.write_text("fields:\n  id: id\n  input: text\n  output: answer\n  model: model\ntags:\n  route: route\n", encoding="utf-8")
    imported = runner.invoke(app, ["import", str(source), "--map", str(mapping), "--project", str(project)])
    assert imported.exit_code == 0, imported.output
    assigned = runner.invoke(app, ["task", "--id", "support-intent", "--tag", "route=classify", "--project", str(project)])
    assert assigned.exit_code == 0, assigned.output
    labels = project / "labels.csv"
    labels.write_text("trace_id,value\n" + "".join(f"t{index},refund\n" for index in range(12)), encoding="utf-8")
    labelled = runner.invoke(app, ["labels", "--task", "support-intent", "--from", str(labels), "--project", str(project)])
    assert labelled.exit_code == 0, labelled.output
    (project / "tasks" / "support-intent" / "eval.yaml").write_text(
        "version: v1\ncriteria:\n- id: label\n  type: label_match\n  must_pass: true\n  weight: 1\n",
        encoding="utf-8",
    )
    split = runner.invoke(app, ["split", "--task", "support-intent", "--seed", "7", "--project", str(project)])
    assert split.exit_code == 0, split.output
    refused = runner.invoke(app, ["baseline", "--task", "support-intent", "--project", str(project)])
    assert refused.exit_code != 0
    assert "no recorded output" in refused.output
    assert "without --config" in refused.output


def test_reimport_warns_when_task_rows_change(tmp_path: Path):
    project = _init_project(tmp_path)
    source = project / "logs.jsonl"
    rows = [
        {"id": "t1", "text": "Please refund the payment.", "answer": "refund", "model": "gpt-4.1-mini", "route": "classify"}
    ]
    _write_jsonl(source, rows)
    mapping = project / "mapping.yaml"
    mapping.write_text(
        "fields:\n  id: id\n  input: text\n  output: answer\n  model: model\ntags:\n  route: route\n",
        encoding="utf-8",
    )
    first = runner.invoke(app, ["import", str(source), "--map", str(mapping), "--project", str(project)])
    assert first.exit_code == 0, first.output
    assigned = runner.invoke(app, ["task", "--id", "support-intent", "--tag", "route=classify", "--project", str(project)])
    assert assigned.exit_code == 0, assigned.output
    same = runner.invoke(app, ["import", str(source), "--map", str(mapping), "--project", str(project)])
    assert same.exit_code == 0, same.output
    assert "pord task" not in same.output
    rows[0]["answer"] = "billing"
    _write_jsonl(source, rows)
    changed = runner.invoke(app, ["import", str(source), "--map", str(mapping), "--project", str(project)])
    assert changed.exit_code == 0, changed.output
    assert "Run `pord task` again." in changed.output
    imported, _ = import_logs(source, {"fields": {"id": "id", "input": "text", "output": "answer", "model": "model"}})
    task_traces = [{"id": "t1", "input_messages": [{"role": "user", "content": "Please refund the payment."}], "output": "refund", "recorded_output": True, "model": "gpt-4.1-mini", "tags": {"route": "classify"}, "output_source": "frontier_output"}]
    assert traces_changed_for_task(task_traces, imported) is True


def test_report_says_when_baseline_model_is_unknown_or_unpriced(tmp_path: Path):
    unknown = _baseline_cost_note({"model": "unknown"}, {"models": {"gpt-4.1-mini": {"input_per_million": 0.4, "output_per_million": 1.6}}})
    assert unknown is not None
    assert "unknown" in unknown
    missing = _baseline_cost_note(
        {"model": "startup-current"},
        {"models": {"gpt-4.1-mini": {"input_per_million": 0.4, "output_per_million": 1.6}}},
    )
    assert missing is not None
    assert "startup-current" in missing
    assert "price table" in missing
    priced = _baseline_cost_note(
        {"model": "gpt-4.1-mini", "cost_inr_per_thousand": {"primary": 1.2}},
        {"models": {"gpt-4.1-mini": {"input_per_million": 0.4, "output_per_million": 1.6}}},
    )
    assert priced is None
    payload = {
        "task_id": "demo",
        "eval_version": "v1",
        "heldout_n": 2,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
        "baseline_cost_note": unknown,
        "recommendation": {"summary": "Do not switch.", "candidates": []},
        "runs": [
            {
                "candidate_id": "baseline",
                "quality": {"mean": 0.5, "low": 0.4, "high": 0.6},
                "n": 2,
                "must_pass_rate": 0.5,
                "cost_inr_per_thousand": {"primary": None},
                "latency_ms": {"p50": 10},
                "quality_by_language": {"en": {"mean": 0.5, "n": 2, "low": 0.4, "high": 0.6}},
            }
        ],
    }
    write_report(tmp_path / "report.md", tmp_path / "report.html", payload, False)
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "The baseline model is unknown" in text


def test_synthetic_report_first_line_is_a_practice_set(tmp_path: Path):
    payload = {
        "task_id": "practice",
        "eval_version": "v1",
        "heldout_n": 2,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
        "recommendation": {"summary": "Do not switch.", "candidates": []},
        "provenance": {"recorded": True, "rows": "synthetic", "labels": "human", "warnings": []},
        "runs": [
            {
                "candidate_id": "baseline",
                "quality": {"mean": 0.5, "low": 0.4, "high": 0.6},
                "n": 2,
                "must_pass_rate": 0.5,
                "cost_inr_per_thousand": {"primary": 3},
                "latency_ms": {"p50": 10},
                "quality_by_language": {"en": {"mean": 0.5, "n": 2, "low": 0.4, "high": 0.6}},
            }
        ],
    }
    write_report(tmp_path / "report.md", tmp_path / "report.html", payload, False)
    first = (tmp_path / "report.md").read_text(encoding="utf-8").splitlines()[0]
    assert first == "This is a practice set, not a decision about a startup's traffic."
    payload["provenance"] = {"recorded": True, "rows": "real", "labels": "human", "warnings": []}
    write_report(tmp_path / "real.md", tmp_path / "real.html", payload, False)
    real_first = (tmp_path / "real.md").read_text(encoding="utf-8").splitlines()[0]
    assert real_first.startswith("# Pord report:")


def test_hinglish_support_labels_are_model_written():
    provenance = Path("examples/hinglish-support/results/provenance.yaml").read_text(encoding="utf-8")
    assert "labels: model" in provenance
    gate = label_gate(
        {
            "rows": "synthetic",
            "labels": "model",
            "licence": "CC-BY-4.0",
            "human_checked": 0,
            "human_agreed": 0,
        }
    )
    assert gate["switch_allowed"] is False
    report = Path("examples/hinglish-support/results/report.md").read_text(encoding="utf-8")
    assert report.splitlines()[0] == "This is a practice set, not a decision about a startup's traffic."
    recommendation = json.loads(Path("examples/hinglish-support/results/recommendation.json").read_text(encoding="utf-8"))
    assert recommendation["decision"] == "do_not_switch"


def test_pilot_mapping_example_includes_model():
    text = Path("docs/pilot.md").read_text(encoding="utf-8")
    assert "model: model" in text
    assert "\u2014" not in text
