from pathlib import Path

from pord.cost import break_even_hourly_inr, self_hosted_cost_per_thousand
from pord.evals import score_output
from pord.workflow import annotate_serving_cost, evaluate_imported
from pord.language_check import check_language_labels
from pord.judge import agreement_report
from pord.metrics import classification_report
from pord.monitor import compare_to_report
from pord.redact import redact_text
from pord.split import assert_no_leakage, assign_groups, make_split
from pord.workflow import blend_cascade_cost, paired_against_baseline, recommend, write_report


def test_prefix_filter_matches_a_full_near_duplicate_scan():
    from pord.split import _near_duplicate_pairs

    texts = [
        "alpha beta gamma delta epsilon zeta eta theta",
        "alpha beta gamma delta epsilon zeta eta iota",
        "alpha beta gamma delta epsilon zeta eta theta extra",
        "one two three four five six seven eight nine ten",
        "shared common words appear in every row alpha",
        "shared common words appear in every row beta",
    ]
    token_sets = {f"t{index}": set(text.split()) for index, text in enumerate(texts)}
    ids = list(token_sets)
    fast = set(_near_duplicate_pairs(ids, token_sets, 0.9))
    slow = set()
    for left in range(len(ids)):
        for right in range(left + 1, len(ids)):
            left_tokens = token_sets[ids[left]]
            right_tokens = token_sets[ids[right]]
            overlap = len(left_tokens & right_tokens) / len(left_tokens | right_tokens)
            if overlap >= 0.9:
                slow.add((ids[left], ids[right]))
    assert fast == slow


def test_near_duplicates_stay_in_one_split():
    traces = []
    for index in range(12):
        text = "please refund the cancelled plan payment" if index < 2 else f"unique ticket text number {index} about delivery"
        traces.append(
            {
                "id": f"t{index}",
                "language": "en",
                "timestamp": f"2026-11-{index + 1:02d}",
                "input_messages": [{"role": "user", "content": text}],
            }
        )
    groups = assign_groups(traces)
    assert groups["t0"] == groups["t1"]
    assert groups["t0"] != groups["t2"]
    split = make_split(traces, seed=3)
    assert_no_leakage(traces, split)
    locations = {}
    for name, ids in split["splits"].items():
        for trace_id in ids:
            locations[trace_id] = name
    assert locations["t0"] == locations["t1"]


def test_time_ordered_split_holds_out_later_groups():
    traces = [
        {
            "id": f"t{index}",
            "language": "en",
            "timestamp": f"2026-11-{index + 1:02d}",
            "input_messages": [{"role": "user", "content": f"ticket {index}"}],
        }
        for index in range(10)
    ]
    split = make_split(traces, seed=1, time_ordered=True)
    assert "t9" in split["splits"]["heldout"]
    assert "t0" in split["splits"]["train"]
    assert_no_leakage(traces, split)


def test_classification_report_and_paired_difference():
    rows = [
        {"trace_id": "a", "language": "en", "label": "refund", "output": "refund", "quality": 1.0},
        {"trace_id": "b", "language": "hi", "label": "refund", "output": "other", "quality": 0.0},
    ]
    report = classification_report(rows)
    assert report["available"] is True
    assert report["overall"]["per_class"]["refund"]["recall"] == 0.5
    assert report["by_language"]["hi"]["confusion"]["refund"]["(invalid)"] == 1
    messy = classification_report(
        [{"language": "en", "label": "refund", "output": "Please refund the payment for the cancelled plan."}]
    )
    assert "(invalid)" in messy["overall"]["per_class"]
    assert "Please refund the payment for the cancelled plan." not in messy["overall"]["per_class"]
    baseline = {"rows": [{"trace_id": "a", "quality": 1.0}, {"trace_id": "b", "quality": 1.0}]}
    candidate = {"rows": rows}
    paired = paired_against_baseline(baseline, candidate)
    assert paired["n"] == 2
    assert paired["mean"] == -0.5


def test_latency_limit_and_cascade_cost():
    baseline = {
        "candidate_id": "baseline",
        "must_pass_rate": 1.0,
        "quality": {"mean": 0.9},
        "quality_by_language": {"en": {"n": 20, "mean": 0.9}},
        "cost_inr_per_thousand": {"primary": 10.0},
        "latency_ms": {"p95": 100},
    }
    candidate = {
        "candidate_id": "cascade",
        "candidate_type": "cascade",
        "must_pass_rate": 1.0,
        "quality": {"mean": 0.9},
        "quality_by_language": {"en": {"n": 20, "mean": 0.9}},
        "cost_inr_per_thousand": {"primary": 2.0},
        "latency_ms": {"p95": 800},
        "fallback_rate": 0.5,
    }
    blended = blend_cascade_cost(baseline, candidate)
    assert blended["primary"] == 6.0
    candidate["cost_inr_per_thousand"] = blended
    decision = recommend(baseline, [baseline, candidate], 0.02, 20, max_latency_p95_ms=500)
    assert decision["decision"] == "do_not_switch"
    assert any("latency" in reason for reason in decision["candidates"][0]["reasons"])


def test_monitor_flags_a_quality_drop():
    previous = {
        "quality": {"mean": 0.9},
        "cost_inr_per_thousand": {"primary": 4.0},
        "fallback_rate": 0.0,
        "quality_by_language": {"en": {"mean": 0.9, "n": 20}},
        "n": 20,
    }
    current = {
        "quality": {"mean": 0.7},
        "cost_inr_per_thousand": {"primary": 4.0},
        "fallback_rate": 0.0,
        "quality_by_language": {"en": {"mean": 0.7, "n": 20}},
        "n": 20,
    }
    result = compare_to_report(previous, current, 0.02)
    assert result["status"] == "changed"
    assert result["flags"]


def test_judge_agreement_and_pan_redaction_and_json_fields():
    report = agreement_report(
        [
            {"language": "en", "judge_passed": True, "human_passed": True},
            {"language": "hi", "judge_passed": True, "human_passed": False},
        ]
    )
    assert report["agreement"] == 0.5
    assert report["by_language"]["hi"]["agreement"] == 0.0
    assert "[id]" in redact_text("PAN ABCDE1234F on file")
    scored = score_output(
        '{"city":"Pune","pin":"411001"}',
        {"id": "t1"},
        {"criteria": [{"id": "fields", "type": "json_fields", "value": {"city": "Pune"}, "weight": 1}]},
        {},
    )
    assert scored["quality"] == 1.0


def test_language_check_reports_agreement():
    traces = [
        {"id": "a", "input_messages": [{"role": "user", "content": "Please refund the payment."}]},
        {"id": "b", "input_messages": [{"role": "user", "content": "Mera refund abhi tak nahi aaya"}]},
    ]
    result = check_language_labels(traces, {"a": "en", "b": "hinglish"})
    assert result["agreement"] == 1.0
    assert result["by_human_language"]["hinglish"]["n"] == 1


def test_report_includes_classification(tmp_path: Path):
    payload = {
        "task_id": "demo",
        "eval_version": "v1",
        "heldout_n": 2,
        "price_table_as_of": "2026-12-20",
        "usd_inr": 92,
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
                "classification": classification_report(
                    [
                        {"language": "en", "label": "refund", "output": "refund"},
                        {"language": "en", "label": "refund", "output": "other"},
                    ]
                ),
            }
        ],
    }
    write_report(tmp_path / "report.md", tmp_path / "report.html", payload, False)
    text = (tmp_path / "report.md").read_text(encoding="utf-8")
    assert "precision" in text
    assert "recall" in text
    assert "must-pass 0.500" in text


def test_default_gpu_cost_is_unchanged_and_measured_latency_changes_it():
    prices = {"gpu": {"hourly_inr": 80, "tokens_per_second": 40, "tokens_per_request": 32, "utilisation_levels": [0.5]}}
    assert round(self_hosted_cost_per_thousand(prices, 0.5), 4) == 35.5556
    measured = self_hosted_cost_per_thousand(prices, 0.5, seconds_per_request=0.2)
    assert round(measured, 4) == 8.8889
    assert round(break_even_hourly_inr(3.4215, 0.2, 0.5), 2) == 30.79


def test_table_cost_stays_the_decision_cost_until_measured_basis():
    prices = {"gpu": {"hourly_inr": 80, "tokens_per_second": 40, "utilisation_levels": [0.5]}}
    run = {
        "cost_basis": "table",
        "utilisation": 0.5,
        "latency_ms": {"p50": 200, "hardware": "CPU"},
        "cost_inr_per_thousand": {"primary": 35.5556, "method": "gpu", "by_utilisation": {"0.5": 35.5556}},
    }
    annotated = annotate_serving_cost(run, prices, 3.4215)
    assert annotated["primary"] == 35.5556
    assert annotated["measured_latency"]["primary"] == 8.8889
    run["cost_basis"] = "measured"
    measured = annotate_serving_cost(run, prices, 3.4215)
    assert measured["method"] == "measured_latency"
    assert measured["primary"] == 8.8889
    assert measured["table_primary"] == 35.5556


def test_imported_outputs_must_cover_the_held_out_set():
    traces = [
        {
            "id": "t1",
            "language": "en",
            "input_messages": [{"role": "user", "content": "refund please"}],
            "output": "refund",
        }
    ]
    suite = {
        "version": "v1",
        "criteria": [
            {"id": "allowed", "type": "allowed_values", "values": ["refund", "other"], "must_pass": True, "weight": 1},
            {"id": "label", "type": "label_match", "must_pass": True, "weight": 1},
        ],
    }
    candidate = {
        "id": "gpu-run",
        "type": "trained",
        "hosting": "self_hosted",
        "serving_hardware": "Tesla T4",
        "cost_basis": "measured",
        "utilisation": 0.5,
    }
    prices = {
        "usd_inr": 92.23,
        "gpu": {"hourly_inr": 80, "tokens_per_second": 40, "utilisation_levels": [0.5]},
    }
    run = evaluate_imported(
        traces,
        ["t1"],
        {"t1": {"output": "refund", "latency_ms": 200}},
        candidate,
        suite,
        {"t1": "refund"},
        prices,
    )
    assert run["quality"]["mean"] == 1
    assert run["must_pass_rate"] == 1
    assert run["latency_ms"]["hardware"] == "Tesla T4"
    assert run["cost_basis"] == "measured"
    try:
        evaluate_imported(traces, ["t1"], {}, candidate, suite, {"t1": "refund"}, prices)
    except ValueError as exc:
        assert "no imported output" in str(exc)
    else:
        raise AssertionError("expected a missing held-out output to fail")


def test_serving_quote_replaces_the_table_cost():
    from pord.serving import apply_serving_quote, worksheet_cost_per_thousand

    assert round(worksheet_cost_per_thousand(36, 0.5, 2), 4) == 10.0
    run = {
        "candidate_id": "local",
        "cost_inr_per_thousand": {"primary": 35.5556, "method": "gpu"},
    }
    updated = apply_serving_quote(
        run,
        {"hourly_inr": 36, "utilisation": 0.5, "requests_per_second": 2, "note": "quoted GPU"},
    )
    assert updated["method"] == "serving_quote"
    assert updated["primary"] == 10.0
    assert updated["table_primary"] == 35.5556


def test_failure_slice_and_cascade_fallback():
    from pord.slices import failure_slice, propose_cascade

    baseline = {
        "rows": [
            {"trace_id": "a", "language": "en", "label": "refund", "output": "refund"},
            {"trace_id": "b", "language": "hi", "label": "billing", "output": "billing"},
            {"trace_id": "c", "language": "en", "label": "billing", "output": "refund"},
        ]
    }
    candidate = {
        "candidate_id": "small",
        "cost_inr_per_thousand": {"primary": 2.0},
        "rows": [
            {"trace_id": "a", "language": "en", "label": "refund", "output": "refund"},
            {"trace_id": "b", "language": "hi", "label": "billing", "output": "refund"},
            {"trace_id": "c", "language": "en", "label": "billing", "output": "refund"},
        ],
    }
    baseline["cost_inr_per_thousand"] = {"primary": 10.0}
    sliced = failure_slice(baseline, candidate)
    assert sliced["by_label"]["billing"]["losses"] == 1
    assert sliced["by_label"]["billing"]["wins"] == 0
    assert sliced["by_label"]["refund"]["candidate_accuracy"] == 1
    suite = {
        "criteria": [
            {"id": "allowed", "type": "allowed_values", "values": ["billing", "refund"], "must_pass": True, "weight": 1},
            {"id": "label", "type": "label_match", "must_pass": True, "weight": 3},
        ]
    }
    proposal = propose_cascade(baseline, candidate, suite)
    assert "refund" in proposal["weak_predicted_labels"]
    assert proposal["fallback_rate"] > 0
    assert proposal["cost_inr_per_thousand"] is not None


def test_missing_heldout_labels_block_scoring(tmp_path: Path):
    import pytest
    import typer
    from pord.cli import _load_task_suite, _require_labels_for_suite

    suite = {"criteria": [{"id": "label", "type": "label_match"}]}
    with pytest.raises(typer.BadParameter):
        _require_labels_for_suite(suite, ["a", "b"], {"a": "billing"})
    _require_labels_for_suite(suite, ["a"], {"a": "billing"})
    with pytest.raises(typer.BadParameter):
        _load_task_suite(tmp_path)


def test_model_labels_and_restricted_licence_block_a_switch():
    from pord.licence import check_licence
    from pord.provenance import label_gate

    gate = label_gate({"rows": "real", "labels": "model", "licence": "CC-BY-4.0"})
    assert gate["switch_allowed"] is False
    checked = label_gate(
        {"rows": "real", "labels": "model", "licence": "CC-BY-4.0", "human_checked": 20, "human_agreed": 19}
    )
    assert checked["switch_allowed"] is True
    restricted = check_licence(
        {"licence": "Sarvam AI Research License. Commercial use needs written permission from Sarvam AI."},
        "commercial",
    )
    assert restricted["eligible"] is False
    allowed = check_licence({"licence": "Apache-2.0"}, "commercial")
    assert allowed["eligible"] is True
    baseline = {
        "candidate_id": "baseline",
        "must_pass_rate": 0.9,
        "quality": {"mean": 0.9},
        "quality_by_language": {"en": {"n": 20, "mean": 0.9}},
        "cost_inr_per_thousand": {"primary": 10.0},
    }
    candidate = {
        "candidate_id": "open",
        "candidate_type": "existing_model",
        "must_pass_rate": 0.95,
        "quality": {"mean": 0.95},
        "quality_by_language": {"en": {"n": 20, "mean": 0.95}},
        "cost_inr_per_thousand": {"primary": 2.0},
        "licence_check": restricted,
    }
    decision = recommend(baseline, [baseline, candidate], 0.02, 20)
    assert decision["decision"] == "do_not_switch"
    candidate["licence_check"] = allowed
    blocked = recommend(baseline, [baseline, candidate], 0.02, 20, provenance_gate=gate)
    assert blocked["decision"] == "do_not_switch"
    passed = recommend(baseline, [baseline, candidate], 0.02, 20, provenance_gate=checked)
    assert passed["decision"] == "switch"
