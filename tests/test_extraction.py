import json
from pathlib import Path

from typer.testing import CliRunner

from pord.cli import app
from pord.evals import score_output
from pord.importer import import_logs, load_mapping
from pord.metrics import extraction_report


runner = CliRunner()
EXAMPLE = Path("examples/extraction-address")


def test_json_fields_still_compares_one_expected_object():
    scored = score_output(
        '{"city":"Pune","pin":"411001"}',
        {"id": "t1"},
        {"criteria": [{"id": "fields", "type": "json_fields", "value": {"city": "Pune"}, "weight": 1}]},
        {},
    )
    assert scored["quality"] == 1.0
    missed = score_output(
        '{"city":"Jaipur","pin":"302001"}',
        {"id": "t1"},
        {"criteria": [{"id": "fields", "type": "json_fields", "value": {"city": "Pune"}, "weight": 1}]},
        {},
    )
    assert missed["quality"] == 0.0


def test_json_record_compares_each_row_with_its_own_label():
    suite = {
        "criteria": [
            {
                "id": "record",
                "type": "json_record",
                "fields": ["city", "pin"],
                "required": ["city", "pin"],
                "weight": 1,
            }
        ]
    }
    labels = {
        "e01": '{"city":"Pune","pin":"411001"}',
        "e02": '{"city":"Jaipur","pin":"302001"}',
    }
    first = score_output('{"city":"Pune","pin":"411001"}', {"id": "e01"}, suite, labels)
    second = score_output('{"city":"Pune","pin":"411001"}', {"id": "e02"}, suite, labels)
    assert first["quality"] == 1.0
    assert second["quality"] == 0.0
    from_reference = score_output(
        '{"city":"Kochi","pin":"682001"}',
        {"id": "e03", "reference": {"city": "Kochi", "pin": "682001"}},
        suite,
        {},
    )
    assert from_reference["quality"] == 1.0
    invalid = score_output("not json", {"id": "e01"}, suite, labels)
    assert invalid["quality"] == 0.0


def test_extraction_report_shows_schema_field_and_exact_match():
    suite = {
        "criteria": [
            {"id": "record", "type": "json_record", "fields": ["city", "pin"], "required": ["city", "pin"]}
        ]
    }
    traces = {
        "e01": {"id": "e01"},
        "e02": {"id": "e02"},
    }
    labels = {
        "e01": '{"city":"Pune","pin":"411001"}',
        "e02": '{"city":"Jaipur","pin":"302001"}',
    }
    rows = [
        {"trace_id": "e01", "output": '{"city":"Pune","pin":"411001"}', "label": labels["e01"]},
        {"trace_id": "e02", "output": '{"city":"Jaipur","pin":"000000"}', "label": labels["e02"]},
    ]
    report = extraction_report(rows, traces, suite, labels)
    assert report["available"] is True
    assert report["schema_valid"] == 1.0
    assert report["exact_match"] == 0.5
    assert report["per_field"]["city"] == 1.0
    assert report["per_field"]["pin"] == 0.5


def test_mapping_keeps_a_reference_record():
    traces, errors = import_logs(EXAMPLE / "logs.jsonl", load_mapping(EXAMPLE / "mapping.yaml"))
    assert errors == []
    assert traces[0]["reference"] == {"city": "Pune", "pin": "411001"}


def test_synthetic_extraction_example_runs_without_calling_it_a_pilot(tmp_path: Path):
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    assert "not a pilot" in readme
    assert "\u2014" not in readme
    project = tmp_path / "extraction"
    assert runner.invoke(app, ["init", str(project), "--name", "extraction"]).exit_code == 0
    imported = runner.invoke(
        app,
        ["import", str(EXAMPLE / "logs.jsonl"), "--map", str(EXAMPLE / "mapping.yaml"), "--project", str(project)],
    )
    assert imported.exit_code == 0, imported.output
    assert runner.invoke(
        app, ["task", "--id", "address-extraction", "--tag", "route=extract-address", "--project", str(project)]
    ).exit_code == 0
    assert runner.invoke(
        app,
        ["labels", "--task", "address-extraction", "--from", str(EXAMPLE / "labels.csv"), "--project", str(project)],
    ).exit_code == 0
    (project / "tasks" / "address-extraction" / "eval.yaml").write_text(
        (EXAMPLE / "eval.yaml").read_text(encoding="utf-8"), encoding="utf-8"
    )
    split = runner.invoke(app, ["split", "--task", "address-extraction", "--seed", "7", "--project", str(project)])
    assert split.exit_code == 0, split.output
    baseline = runner.invoke(app, ["baseline", "--task", "address-extraction", "--project", str(project)])
    assert baseline.exit_code == 0, baseline.output
    candidates = runner.invoke(
        app,
        [
            "candidates",
            "--task",
            "address-extraction",
            "--config",
            str(EXAMPLE / "candidates.yaml"),
            "--project",
            str(project),
        ],
    )
    assert candidates.exit_code == 0, candidates.output
    report = runner.invoke(app, ["report", "--task", "address-extraction", "--project", str(project)])
    assert report.exit_code == 0, report.output
    text = (project / "tasks" / "address-extraction" / "reports" / "report.md").read_text(encoding="utf-8")
    assert "extraction schema validity" in text
    assert "exact match" in text
    assert "field match" in text
    recommendation = json.loads(
        (project / "tasks" / "address-extraction" / "reports" / "recommendation.json").read_text(encoding="utf-8")
    )
    assert recommendation["decision"] in {"switch", "do_not_switch"}
