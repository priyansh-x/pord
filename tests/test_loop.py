from pathlib import Path

from pord.demo import build_example_files, run_demo
from pord.importer import import_logs, load_mapping
from pord.language import detect_language
from pord.provenance import summarise, training_gate
from pord.split import assert_no_leakage, make_split
from pord.train import prepare_training


def test_language_labels():
    assert detect_language("Please refund the payment.")["language"] == "en"
    assert detect_language("कृपया पैसा वापस करें।")["language"] == "hi"
    assert detect_language("Mera refund abhi tak nahi aaya")["language"] == "hinglish"
    assert detect_language("मेरे बिल में दो बार शुल्क लग गया है। धन्यवाद।")["language"] == "hi"


def test_import_keeps_raw_and_maps_tags(tmp_path: Path):
    example = tmp_path / "example"
    build_example_files(example)
    traces, errors = import_logs(example / "logs.jsonl", load_mapping(example / "mapping.yaml"))
    assert not errors
    assert traces[0]["raw"]["ticket_id"] == traces[0]["id"]
    assert traces[0]["tags"]["route"] == "classify-ticket"
    assert traces[0]["tokens_estimated"] is False


def test_split_has_no_group_leakage(tmp_path: Path):
    example = tmp_path / "example"
    build_example_files(example)
    traces, _ = import_logs(example / "logs.jsonl", load_mapping(example / "mapping.yaml"))
    split = make_split(traces, seed=7)
    assert_no_leakage(traces, split)
    again = make_split(traces, seed=7)
    assert split["splits"] == again["splits"]
    heldout = set(split["splits"]["heldout"])
    train = set(split["splits"]["train"])
    assert heldout.isdisjoint(train)


def test_frontier_training_requires_confirmation():
    traces = [{"id": "a", "output_source": "frontier_output", "provider": "openai"}]
    summary = summarise(traces, ["a"])
    allowed, message = training_gate(summary, "warn", confirmed=False)
    assert allowed is False
    assert "openai" in message
    allowed, _ = training_gate(summary, "warn", confirmed=True)
    assert allowed is True
    allowed, _ = training_gate(summary, "block", confirmed=True)
    assert allowed is False


def test_prepare_training_rejects_heldout_overlap(tmp_path: Path):
    traces = [{"id": "a", "output_source": "human", "provider": "local"}]
    try:
        prepare_training(traces, ["a"], [], ["a"], "warn", False, tmp_path)
    except ValueError as exc:
        assert "held-out" in str(exc)
    else:
        raise AssertionError("expected overlap to fail")


def test_demo_loop(tmp_path: Path):
    report = run_demo(tmp_path / "demo")
    text = report.read_text(encoding="utf-8")
    assert "Pord report" in text
    assert "held-out" in text.lower() or "Held-out" in text
    recommendation = (tmp_path / "demo" / "tasks" / "ticket-classification" / "reports" / "recommendation.json").read_text()
    assert "do_not_switch" in recommendation or "switch" in recommendation
