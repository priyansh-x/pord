from pathlib import Path

from typer.testing import CliRunner

from pord.baseline import (
    UNTUNED_WARNING,
    assert_tuning_ids_allowed,
    build_tuning_record,
    parse_tuned_flag,
    tuning_status,
    tuning_warning,
)
from pord.cli import app
from pord.workflow import recommend, write_report


runner = CliRunner()


def test_tuning_status_and_untuned_warning():
    assert parse_tuned_flag("true") is True
    assert parse_tuned_flag("false") is False
    assert parse_tuned_flag(None) is None
    assert tuning_status(None) == "not recorded"
    assert tuning_status({"baseline_tuned": None}) == "not recorded"
    assert tuning_status({"baseline_tuned": True}) == "yes"
    assert tuning_status({"baseline_tuned": False}) == "no"
    assert tuning_warning("yes") is None
    assert tuning_warning("no") == UNTUNED_WARNING
    assert tuning_warning("not recorded") == UNTUNED_WARNING


def test_tuning_ids_cannot_use_heldout_rows():
    split = {"splits": {"train": ["t1", "t2"], "validation": ["t3"], "heldout": ["t4"]}}
    assert_tuning_ids_allowed(["t1", "t3"], split)
    try:
        assert_tuning_ids_allowed(["t4"], split)
    except ValueError as exc:
        assert "held-out" in str(exc)
    else:
        raise AssertionError("expected held-out tuning ids to fail")
    try:
        build_tuning_record(True, "", ["t1"], split)
    except ValueError as exc:
        assert "note" in str(exc)
    else:
        raise AssertionError("expected a tuned baseline without a note to fail")
    record = build_tuning_record(True, "10 retrieved examples from the train split", ["t1"], split)
    assert record["baseline_tuned"] is True


def test_untuned_warning_does_not_change_the_verdict():
    baseline = {
        "candidate_id": "baseline",
        "must_pass_rate": 0.7,
        "quality": {"mean": 0.724},
        "quality_by_language": {"en": {"n": 20, "mean": 0.724}},
        "cost_inr_per_thousand": {"primary": 10.0},
    }
    candidate = {
        "candidate_id": "small",
        "candidate_type": "existing_model",
        "must_pass_rate": 0.9,
        "quality": {"mean": 0.9},
        "quality_by_language": {"en": {"n": 20, "mean": 0.9}},
        "cost_inr_per_thousand": {"primary": 2.0},
    }
    decision = recommend(baseline, [baseline, candidate], 0.02, 20)
    assert decision["decision"] == "switch"


def test_report_shows_baseline_tuning_near_the_top(tmp_path: Path):
    payload = {
        "task_id": "demo",
        "eval_version": "v1",
        "heldout_n": 2,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
        "baseline_tuned": "not recorded",
        "recommendation": {"summary": "Do not switch.", "candidates": []},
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
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    tuned_at = lines.index("Baseline prompt tuned: not recorded")
    assert tuned_at < lines.index("## Candidates")
    assert UNTUNED_WARNING in text
    payload["baseline_tuned"] = "yes"
    payload["baseline_tuning_note"] = "10 retrieved examples from the train split"
    write_report(tmp_path / "tuned.md", tmp_path / "tuned.html", payload, False)
    tuned = (tmp_path / "tuned.md").read_text(encoding="utf-8")
    assert "Baseline prompt tuned: yes" in tuned
    assert "10 retrieved examples from the train split" in tuned
    assert UNTUNED_WARNING not in tuned
    payload["baseline_tuned"] = "no"
    write_report(tmp_path / "untuned.md", tmp_path / "untuned.html", payload, False)
    untuned = (tmp_path / "untuned.md").read_text(encoding="utf-8")
    assert "Baseline prompt tuned: no" in untuned
    assert UNTUNED_WARNING in untuned


def test_cli_records_tuning_and_refuses_heldout_ids(tmp_path: Path):
    project = tmp_path / "pilot"
    assert runner.invoke(app, ["init", str(project), "--name", "pilot"]).exit_code == 0
    source = project / "logs.jsonl"
    rows = []
    labels = ["trace_id,value"]
    for index in range(12):
        rows.append(
            {
                "id": f"t{index}",
                "text": f"ticket {index} about refund",
                "answer": "refund",
                "model": "gpt-4.1-mini",
                "route": "classify",
            }
        )
        labels.append(f"t{index},refund")
    source.write_text("".join(__import__("json").dumps(row) + "\n" for row in rows), encoding="utf-8")
    mapping = project / "mapping.yaml"
    mapping.write_text(
        "fields:\n  id: id\n  input: text\n  output: answer\n  model: model\ntags:\n  route: route\n",
        encoding="utf-8",
    )
    assert runner.invoke(app, ["import", str(source), "--map", str(mapping), "--project", str(project)]).exit_code == 0
    assert runner.invoke(
        app, ["task", "--id", "support-intent", "--tag", "route=classify", "--project", str(project)]
    ).exit_code == 0
    labels_path = project / "labels.csv"
    labels_path.write_text("\n".join(labels) + "\n", encoding="utf-8")
    assert runner.invoke(
        app, ["labels", "--task", "support-intent", "--from", str(labels_path), "--project", str(project)]
    ).exit_code == 0
    (project / "tasks" / "support-intent" / "eval.yaml").write_text(
        "version: v1\ncriteria:\n- id: label\n  type: label_match\n  must_pass: true\n  weight: 1\n",
        encoding="utf-8",
    )
    split = runner.invoke(app, ["split", "--task", "support-intent", "--seed", "7", "--project", str(project)])
    assert split.exit_code == 0, split.output
    heldout = __import__("json").loads((project / "tasks" / "support-intent" / "split.json").read_text())["splits"][
        "heldout"
    ]
    bad_ids = project / "heldout-ids.txt"
    bad_ids.write_text(heldout[0] + "\n", encoding="utf-8")
    refused = runner.invoke(
        app,
        [
            "baseline",
            "--task",
            "support-intent",
            "--baseline-tuned",
            "true",
            "--tuning-note",
            "tried held-out rows",
            "--tuning-ids",
            str(bad_ids),
            "--project",
            str(project),
        ],
    )
    assert refused.exit_code != 0
    assert "held-out" in refused.output
    train_ids = __import__("json").loads((project / "tasks" / "support-intent" / "split.json").read_text())["splits"][
        "train"
    ]
    good_ids = project / "train-ids.txt"
    good_ids.write_text(train_ids[0] + "\n", encoding="utf-8")
    scored = runner.invoke(
        app,
        [
            "baseline",
            "--task",
            "support-intent",
            "--baseline-tuned",
            "true",
            "--tuning-note",
            "few-shot examples from the train split",
            "--tuning-ids",
            str(good_ids),
            "--project",
            str(project),
        ],
    )
    assert scored.exit_code == 0, scored.output
    report = runner.invoke(app, ["report", "--task", "support-intent", "--project", str(project)])
    assert report.exit_code == 0, report.output
    text = (project / "tasks" / "support-intent" / "reports" / "report.md").read_text(encoding="utf-8")
    assert "Baseline prompt tuned: yes" in text
    assert "few-shot examples from the train split" in text
    assert UNTUNED_WARNING not in text


def test_pilot_docs_describe_baseline_tuning():
    text = Path("docs/pilot.md").read_text(encoding="utf-8")
    assert "Baseline prompt tuned" in text
    assert "never on held-out" in text.lower() or "Never use held-out rows" in text
    assert "\u2014" not in text
