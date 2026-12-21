"""The version 0 loop: profile, split, evaluate, report, export."""

from __future__ import annotations

import hashlib
import json
import platform
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from pord.baseline import UNTUNED_WARNING
from pord.cost import (
    break_even_hourly_inr,
    hosted_cost_per_thousand,
    load_prices,
    self_hosted_cost_per_thousand,
    to_inr,
    trace_cost_usd,
)
from pord.evals import load_labels, score_output
from pord.judge import judge_output
from pord.metrics import classification_report
from pord.providers import ProviderError, complete
from pord.stats import bootstrap_interval, mean, paired_difference
from pord.store import read_json, read_jsonl, read_yaml, write_json, write_jsonl, write_yaml


def _language_methods(traces: list[dict[str, Any]]) -> str:
    methods = sorted({str(trace.get("language_method") or "unknown") for trace in traces})
    return ", ".join(methods) if methods else "unknown"


def profile_traces(traces: list[dict[str, Any]], prices: dict[str, Any]) -> dict[str, Any]:
    languages = Counter(str(trace.get("language", "unknown")) for trace in traces)
    models = Counter(str(trace.get("model", "unknown")) for trace in traces)
    output_types = Counter(_output_type(str(trace.get("output", ""))) for trace in traces)
    errors = sum(1 for trace in traces if trace.get("status") not in (None, "ok"))
    estimated = sum(1 for trace in traces if trace.get("tokens_estimated"))
    total_usd = 0.0
    missing_price = 0
    by_language_cost: dict[str, float] = defaultdict(float)
    for trace in traces:
        usd, missing = trace_cost_usd(trace, prices)
        if missing and trace.get("cost_original") is None:
            missing_price += 1
        total_usd += usd
        by_language_cost[str(trace.get("language", "unknown"))] += to_inr(usd, prices)
    timestamps = [trace.get("timestamp") for trace in traces if trace.get("timestamp")]
    return {
        "traces": len(traces),
        "time_range": [min(timestamps), max(timestamps)] if timestamps else [],
        "models": dict(models),
        "languages": dict(languages),
        "output_types": dict(output_types),
        "errors": errors,
        "tokens_estimated_traces": estimated,
        "cost_usd": round(total_usd, 6),
        "cost_inr": round(to_inr(total_usd, prices), 2),
        "cost_inr_by_language": {key: round(value, 2) for key, value in by_language_cost.items()},
        "usd_inr": prices.get("usd_inr"),
        "price_table_as_of": prices.get("as_of"),
        "missing_price_traces": missing_price,
        "language_method": _language_methods(traces),
    }


def evaluate_candidate(
    traces: list[dict[str, Any]],
    heldout_ids: list[str],
    candidate: dict[str, Any],
    suite: dict[str, Any],
    labels: dict[str, str],
    prices: dict[str, Any],
    offline: bool,
    cache_dir: Path,
) -> dict[str, Any]:
    by_id = {trace["id"]: trace for trace in traces}
    rows = []
    cache_dir.mkdir(parents=True, exist_ok=True)
    for trace_id in heldout_ids:
        trace = by_id[trace_id]
        cached = _cache_get(cache_dir, candidate, trace)
        if cached:
            generated = cached
        elif candidate.get("provider") == "recorded":
            generated = {
                "output": trace["output"],
                "latency_ms": trace.get("latency_ms"),
                "data_location": "recorded log",
                "input_tokens": trace.get("input_tokens"),
                "output_tokens": trace.get("output_tokens"),
            }
        else:
            generated = complete(candidate, trace["input_messages"], offline=offline)
            _cache_put(cache_dir, candidate, trace, generated)
        judge_verdicts = None
        if any(item.get("type") == "judge" for item in suite.get("criteria") or []):
            try:
                judge_verdicts = judge_output(suite, trace, generated["output"], offline=offline)
            except ProviderError as exc:
                judge_verdicts = {
                    item["id"]: {"passed": False, "reason": str(exc)}
                    for item in suite.get("criteria") or []
                    if item.get("type") == "judge"
                }
        fallback = False
        if candidate.get("type") == "cascade" and not _allowed_output(generated["output"], suite):
            generated = {
                "output": trace["output"],
                "latency_ms": trace.get("latency_ms"),
                "data_location": "baseline fallback",
                "input_tokens": trace.get("input_tokens"),
                "output_tokens": trace.get("output_tokens"),
            }
            fallback = True
            judge_verdicts = None
        scored = score_output(generated["output"], trace, suite, labels, judge_verdicts)
        rows.append(
            {
                "trace_id": trace_id,
                "language": trace.get("language"),
                "output": generated["output"],
                "quality": scored["quality"],
                "must_pass": scored["must_pass"],
                "criteria": scored["criteria"],
                "latency_ms": generated.get("latency_ms"),
                "data_location": generated.get("data_location"),
                "input_tokens": generated.get("input_tokens"),
                "output_tokens": generated.get("output_tokens"),
                "label": labels.get(trace_id),
                "reference": trace.get("reference"),
                "fallback": fallback,
            }
        )
        if len(rows) % 250 == 0 or len(rows) == len(heldout_ids):
            print(f"{candidate.get('id')}: scored {len(rows)}/{len(heldout_ids)}", flush=True)
    summary = summarise_run(candidate, rows, prices)
    summary["eval_version"] = suite.get("version")
    summary["judge_model"] = (suite.get("judge") or {}).get("model")
    return summary


def evaluate_imported(
    traces: list[dict[str, Any]],
    heldout_ids: list[str],
    outputs: dict[str, dict[str, Any]],
    candidate: dict[str, Any],
    suite: dict[str, Any],
    labels: dict[str, str],
    prices: dict[str, Any],
) -> dict[str, Any]:
    """Score outputs produced elsewhere, such as a Colab GPU run, on the same held-out set."""
    missing = [trace_id for trace_id in heldout_ids if trace_id not in outputs]
    if missing:
        raise ValueError(f"{len(missing)} held-out traces have no imported output. First missing id: {missing[0]}")
    by_id = {trace["id"]: trace for trace in traces}
    rows = []
    hardware = str(candidate.get("serving_hardware") or "imported run")
    for trace_id in heldout_ids:
        trace = by_id[trace_id]
        generated = outputs[trace_id]
        output = str(generated.get("output") or "")
        scored = score_output(output, trace, suite, labels, None)
        rows.append(
            {
                "trace_id": trace_id,
                "language": trace.get("language"),
                "output": output,
                "quality": scored["quality"],
                "must_pass": scored["must_pass"],
                "criteria": scored["criteria"],
                "latency_ms": generated.get("latency_ms"),
                "data_location": hardware,
                "input_tokens": generated.get("input_tokens"),
                "output_tokens": generated.get("output_tokens"),
                "label": labels.get(trace_id),
                "reference": trace.get("reference"),
                "fallback": False,
            }
        )
    summary = summarise_run(candidate, rows, prices)
    summary["eval_version"] = suite.get("version")
    summary["latency_ms"]["hardware"] = hardware
    summary["cost_basis"] = candidate.get("cost_basis", "table")
    summary["utilisation"] = candidate.get("utilisation", 0.5)
    return summary


def annotate_serving_cost(
    run: dict[str, Any],
    prices: dict[str, Any],
    baseline_cost_per_thousand: float | None,
) -> dict[str, Any]:
    cost = dict(run.get("cost_inr_per_thousand") or {})
    if cost.get("method") not in {"gpu", "measured_latency"}:
        return cost
    p50 = (run.get("latency_ms") or {}).get("p50")
    if p50 is None or float(p50) <= 0:
        return cost
    seconds = float(p50) / 1000
    levels = prices["gpu"]["utilisation_levels"]
    measured = {
        str(level): round(self_hosted_cost_per_thousand(prices, float(level), seconds_per_request=seconds), 4)
        for level in levels
    }
    utilisation = str(run.get("utilisation", 0.5))
    primary_measured = measured.get(utilisation, measured.get("0.5", next(iter(measured.values()))))
    cost["measured_latency"] = {
        "primary": primary_measured,
        "by_utilisation": measured,
        "seconds_per_request": round(seconds, 4),
        "hardware": (run.get("latency_ms") or {}).get("hardware"),
        "note": "Uses sequential p50 latency. This is not a batched serving measurement.",
    }
    if baseline_cost_per_thousand is not None:
        cost["break_even_hourly_inr"] = {
            str(level): round(break_even_hourly_inr(float(baseline_cost_per_thousand), seconds, float(level)), 2)
            for level in levels
        }
    if run.get("cost_basis") == "measured":
        cost["table_primary"] = cost.get("table_primary", cost.get("primary"))
        cost["primary"] = primary_measured
        cost["by_utilisation"] = measured
        cost["method"] = "measured_latency"
    return cost


def summarise_run(candidate: dict[str, Any], rows: list[dict[str, Any]], prices: dict[str, Any]) -> dict[str, Any]:
    qualities = [float(row["quality"]) for row in rows]
    by_language: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        by_language[str(row.get("language") or "unknown")].append(float(row["quality"]))
    latencies = sorted(float(row["latency_ms"]) for row in rows if row.get("latency_ms") is not None)
    avg_in = mean([float(row.get("input_tokens") or 0) for row in rows])
    avg_out = mean([float(row.get("output_tokens") or 0) for row in rows])
    cost = _candidate_cost(candidate, avg_in, avg_out, prices)
    return {
        "candidate_id": candidate["id"],
        "candidate_type": candidate.get("type"),
        "provider": candidate.get("provider"),
        "model": candidate.get("model"),
        "n": len(rows),
        "quality": bootstrap_interval(qualities),
        "must_pass_rate": mean([1.0 if row["must_pass"] else 0.0 for row in rows]),
        "quality_by_language": {
            language: {"n": len(values), **bootstrap_interval(values)} for language, values in sorted(by_language.items())
        },
        "latency_ms": {
            "p50": _percentile(latencies, 0.5),
            "p95": _percentile(latencies, 0.95),
            "n": len(latencies),
            "n_rows": len(rows),
            "hardware": platform.platform(),
        },
        "cost_inr_per_thousand": cost,
        "cost_basis": candidate.get("cost_basis", "table"),
        "utilisation": candidate.get("utilisation", 0.5),
        "measured_throughput": candidate.get("measured_throughput"),
        "data_locations": sorted({str(row.get("data_location")) for row in rows}),
        "fallback_rate": mean([1.0 if row.get("fallback") else 0.0 for row in rows]),
        "classification": classification_report(rows),
        "licence": candidate.get("licence"),
        "commercial_use": candidate.get("commercial_use"),
        "rows": rows,
    }


def paired_against_baseline(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    base_rows = {row["trace_id"]: float(row["quality"]) for row in baseline.get("rows") or []}
    paired_candidate = []
    paired_baseline = []
    for row in candidate.get("rows") or []:
        if row["trace_id"] not in base_rows:
            continue
        paired_candidate.append(float(row["quality"]))
        paired_baseline.append(base_rows[row["trace_id"]])
    interval = paired_difference(paired_candidate, paired_baseline)
    return {
        "n": len(paired_candidate),
        "mean": round(interval["mean"], 4),
        "low": round(interval["low"], 4),
        "high": round(interval["high"], 4),
    }


def blend_cascade_cost(baseline: dict[str, Any], candidate: dict[str, Any]) -> dict[str, Any]:
    cost = dict(candidate.get("cost_inr_per_thousand") or {})
    if candidate.get("candidate_type") != "cascade":
        return cost
    rate = float(candidate.get("fallback_rate") or 0)
    candidate_cost = cost.get("primary")
    baseline_cost = (baseline.get("cost_inr_per_thousand") or {}).get("primary")
    if candidate_cost is None or baseline_cost is None:
        return cost
    blended = (1 - rate) * float(candidate_cost) + rate * float(baseline_cost)
    cost["candidate_only"] = candidate_cost
    cost["primary"] = round(blended, 4)
    cost["fallback_share"] = round(rate, 4)
    cost["method"] = "cascade_blend"
    return cost


def recommend(
    baseline: dict[str, Any],
    candidates: list[dict[str, Any]],
    tolerance: float,
    min_language_n: int,
    max_latency_p95_ms: float | None = None,
    provenance_gate: dict[str, Any] | None = None,
) -> dict[str, Any]:
    decisions = []
    winner = None
    for candidate in candidates:
        if candidate["candidate_id"] == baseline["candidate_id"]:
            continue
        reasons = []
        passed = True
        licence = candidate.get("licence_check") or {}
        if licence and not licence.get("eligible", True):
            passed = False
            reasons.append(str(licence.get("reason") or "licence does not allow the stated use"))
        if provenance_gate and not provenance_gate.get("switch_allowed", True):
            passed = False
            reasons.append(str(provenance_gate.get("reason") or "label provenance does not allow a switch"))
        if candidate["must_pass_rate"] + 1e-9 < baseline["must_pass_rate"] - tolerance:
            passed = False
            reasons.append("must-pass rate is worse than the baseline beyond tolerance")
        if candidate["quality"]["mean"] + 1e-9 < baseline["quality"]["mean"] - tolerance:
            passed = False
            reasons.append("overall quality is worse than the baseline beyond tolerance")
        for language, stats in candidate["quality_by_language"].items():
            base_stats = baseline["quality_by_language"].get(language)
            if not base_stats or stats["n"] < min_language_n:
                passed = False
                reasons.append(f"{language} has too few held-out examples to pass")
                continue
            if stats["mean"] + 1e-9 < base_stats["mean"] - tolerance:
                passed = False
                reasons.append(f"{language} quality is worse than the baseline beyond tolerance")
        base_cost = baseline["cost_inr_per_thousand"].get("primary")
        cand_cost = candidate["cost_inr_per_thousand"].get("primary")
        if base_cost is None or cand_cost is None:
            passed = False
            reasons.append("cost could not be compared")
        elif cand_cost >= base_cost:
            passed = False
            reasons.append("cost per 1,000 requests is not lower than the baseline")
        if max_latency_p95_ms is not None:
            p95 = (candidate.get("latency_ms") or {}).get("p95")
            if p95 is None:
                passed = False
                reasons.append("latency p95 was not recorded, so the task latency limit could not be checked")
            elif float(p95) > float(max_latency_p95_ms):
                passed = False
                reasons.append(f"latency p95 {p95} ms is above the task limit of {max_latency_p95_ms} ms")
        if passed and not reasons:
            reasons.append("quality held within tolerance and cost is lower")
        elif passed:
            reasons.append("quality held on languages with enough examples, and cost is lower")
        decisions.append({"candidate_id": candidate["candidate_id"], "passed": passed, "reasons": reasons})
        rank = {"prompt_variant": 0, "existing_model": 1, "trained": 2}.get(str(candidate.get("candidate_type")), 3)
        if passed and (
            winner is None
            or cand_cost < winner["cost"]
            or (cand_cost == winner["cost"] and rank < winner["rank"])
        ):
            winner = {"candidate_id": candidate["candidate_id"], "cost": cand_cost, "rank": rank}
    if winner:
        return {
            "decision": "switch",
            "candidate_id": winner["candidate_id"],
            "summary": f"Switch to {winner['candidate_id']}. It passed the held-out comparison and costs less.",
            "candidates": decisions,
        }
    return {
        "decision": "do_not_switch",
        "candidate_id": None,
        "summary": "Do not switch. No cheaper candidate passed the held-out comparison.",
        "candidates": decisions,
    }


def write_report(path_md: Path, path_html: Path, payload: dict[str, Any], include_examples: bool) -> None:
    lines = []
    provenance = payload.get("provenance") or {}
    if provenance.get("rows") == "synthetic":
        lines.append("This is a practice set, not a decision about a startup's traffic.")
        lines.append("")
    lines.extend(
        [
            f"# Pord report: {payload['task_id']}",
            "",
            payload["recommendation"]["summary"],
            "",
            f"Baseline prompt tuned: {payload.get('baseline_tuned') or 'not recorded'}",
        ]
    )
    if payload.get("baseline_tuning_note"):
        lines.append(f"Baseline tuning note: {payload['baseline_tuning_note']}")
    warning = None
    status = payload.get("baseline_tuned") or "not recorded"
    if status in {"no", "not recorded"}:
        lines.append(UNTUNED_WARNING)
    lines.extend(
        [
            "",
            f"Eval suite: {payload['eval_version']}. Held-out examples: {payload['heldout_n']}.",
            f"Price table date: {payload['price_table_as_of']}. USD/INR: {payload['usd_inr']}.",
        ]
    )
    if payload.get("baseline_cost_note"):
        lines.append(str(payload["baseline_cost_note"]))
    lines.extend(
        [
            "",
            "## Candidates",
            "",
        ]
    )
    for run in payload["runs"]:
        quality = run["quality"]
        lines.append(
            f"- {run['candidate_id']}: quality {quality['mean']:.3f} "
            f"(95% interval {quality['low']:.3f} to {quality['high']:.3f}), "
            f"n={run['n']}, must-pass {float(run.get('must_pass_rate') or 0):.3f}, "
            f"cost INR {run['cost_inr_per_thousand'].get('primary')}/1k, "
            + _latency_text(run)
            + (f", fallback rate {run.get('fallback_rate', 0):.2f}" if run.get("fallback_rate") else "")
        )
        cost = run.get("cost_inr_per_thousand") or {}
        utilisation = cost.get("by_utilisation")
        if utilisation:
            shown = ", ".join(f"{level}: INR {value}" for level, value in utilisation.items())
            lines.append(f"  - self-hosted cost by utilisation: {shown}")
        measured = cost.get("measured_latency")
        if measured and cost.get("method") != "measured_latency":
            lines.append(
                f"  - sequential latency on {measured.get('hardware')} implies INR {measured.get('primary')}/1k "
                f"at the stated utilisation. The decision cost above still uses the default GPU table."
            )
        throughput = cost.get("measured_throughput")
        if throughput:
            if throughput.get("missing"):
                lines.append(f"  - {throughput.get('note')}")
            else:
                lines.append(
                    f"  - measured throughput: {throughput.get('requests_per_second')} requests/second, "
                    f"batch size {throughput.get('batch_size')}, hardware {throughput.get('hardware')}, "
                    f"GPU INR {throughput.get('hourly_inr')}/hour from {throughput.get('price_source')}. "
                    f"Implied cost INR {throughput.get('primary')}/1k. {throughput.get('note')}"
                )
        if cost.get("method") == "measured_throughput":
            lines.append(
                f"  - decision cost uses measured throughput on the startup serving setup. "
                f"The default table cost was INR {cost.get('table_primary')}/1k."
            )
        if cost.get("method") == "measured_latency":
            lines.append(
                f"  - decision cost uses sequential p50 latency on {measured.get('hardware') if measured else 'the serving hardware'}. "
                f"The default table cost was INR {cost.get('table_primary')}/1k."
            )
        break_even = cost.get("break_even_hourly_inr")
        if break_even:
            shown = ", ".join(f"{level}: INR {value}/hour" for level, value in break_even.items())
            lines.append(f"  - break-even hourly price at this measured latency: {shown}")
        for language, stats in run["quality_by_language"].items():
            lines.append(
                f"  - {language}: {stats['mean']:.3f} on {stats['n']} examples "
                f"({stats['low']:.3f} to {stats['high']:.3f})"
            )
        paired = run.get("paired_difference")
        if paired:
            lines.append(
                f"  - paired quality difference versus baseline: {paired['mean']:.3f} "
                f"({paired['low']:.3f} to {paired['high']:.3f}) on {paired['n']} examples"
            )
        if cost.get("method") == "serving_quote":
            quote = cost.get("serving_quote") or {}
            lines.append(
                f"  - serving quote: INR {quote.get('hourly_inr')}/hour, "
                f"{quote.get('requests_per_second')} requests/second, utilisation {quote.get('utilisation')}. "
                f"The price-table cost was INR {cost.get('table_primary')}/1k."
            )
        licence = run.get("licence_check")
        if licence:
            lines.append(f"  - licence: {licence.get('status')}. {licence.get('reason')}")
        slice_ = run.get("failure_slice") or {}
        losses = _slice_lines(slice_.get("by_label") or {}, worse=True)
        wins = _slice_lines(slice_.get("by_label") or {}, worse=False)
        if losses:
            lines.append(f"  - labels where the candidate loses to the baseline: {losses}")
        if wins:
            lines.append(f"  - labels where the candidate beats the baseline: {wins}")
        if cost.get("method") == "cascade_blend":
            lines.append(
                f"  - cascade cost blends candidate cost INR {cost.get('candidate_only')}/1k "
                f"with baseline fallback on {cost.get('fallback_share')} of requests"
            )
        classification = run.get("classification") or {}
        if classification.get("available"):
            overall = classification["overall"]
            lines.append(f"  - classification accuracy {overall['accuracy']:.3f} on {overall['n']} labelled examples")
            for label, scores in overall["per_class"].items():
                if scores["support"] == 0 and label != "(invalid)":
                    continue
                lines.append(
                    f"    - {label}: precision {scores['precision']:.3f}, recall {scores['recall']:.3f}, "
                    f"support {scores['support']}"
                )
            for language, scores in (classification.get("by_language") or {}).items():
                mistakes = _confusion_mistakes(scores.get("confusion") or {})
                if mistakes:
                    lines.append(f"    - {language} confusion: {mistakes}")
        extraction = run.get("extraction") or {}
        if extraction.get("available"):
            lines.append(
                f"  - extraction schema validity {extraction['schema_valid']:.3f}, "
                f"exact match {extraction['exact_match']:.3f} on {extraction['n']} records"
            )
            for field, rate in (extraction.get("per_field") or {}).items():
                lines.append(f"    - {field}: field match {rate:.3f}")
    provenance = payload.get("provenance")
    if provenance:
        lines.extend(["", "## Provenance", ""])
        if provenance.get("recorded"):
            lines.append(
                f"Rows: {provenance.get('rows')}. Labels: {provenance.get('labels')}. "
                f"Licence: {provenance.get('licence') or 'not recorded'}."
            )
        lines.extend(f"- {warning}" for warning in provenance.get("warnings") or [])
    proposals = [proposal for proposal in payload.get("cascade_proposals") or [] if proposal.get("weak_predicted_labels")]
    if proposals:
        lines.extend(["", "## Cascade proposals", ""])
        for proposal in proposals:
            weak_labels = proposal.get("weak_predicted_labels") or []
            weak = ", ".join(weak_labels[:8]) or "none"
            if len(weak_labels) > 8:
                weak += f", and {len(weak_labels) - 8} more"
            lines.append(
                f"- {proposal.get('candidate_id')}: fall back when the candidate predicts {weak}. "
                f"Fallback rate {proposal.get('fallback_rate')}, quality {proposal.get('quality')}, "
                f"cost INR {proposal.get('cost_inr_per_thousand')}/1k. {proposal.get('note')}"
            )
    lines.extend(["", "## Why", ""])
    for item in payload["recommendation"]["candidates"]:
        verdict = "passed" if item["passed"] else "did not pass"
        lines.append(f"- {item['candidate_id']} {verdict}: {'; '.join(item['reasons'])}")
    if payload.get("warnings"):
        lines.extend(["", "## Warnings", ""])
        lines.extend(f"- {warning}" for warning in payload["warnings"])
    lines.extend(
        [
            "",
            "## Rollout plan",
            "",
            "A person approves each stage. The local proxy can then:",
            "1. Keep the current model as the fallback.",
            "2. Shadow the new bundle on a copy of live requests.",
            "3. Send about 5 percent of traffic, then 25, then 50, then 100, recording who approved each step.",
            "4. Fall back on timeout, error, or an invalid label.",
            "5. Roll back by sending the task to the previous route.",
            "",
            "Language labels use the method recorded on each trace and should be checked on a sample.",
        ]
    )
    if include_examples:
        lines.extend(["", "## Disagreements", ""])
        for example in payload.get("disagreements") or []:
            lines.append(
                f"- {example['trace_id']} ({example['language']}): baseline={example['baseline']!r} "
                f"candidate={example['candidate']!r} label={example['label']!r}"
            )
    path_md.parent.mkdir(parents=True, exist_ok=True)
    path_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    body = _escape(path_md.read_text(encoding="utf-8"))
    html = (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        f"<title>Pord report: {_escape(str(payload['task_id']))}</title>"
        "<style>body{font-family:sans-serif;max-width:800px;margin:1.5rem auto;padding:0 1rem;line-height:1.45}"
        "pre{white-space:pre-wrap}</style></head><body><pre>"
        + body
        + "</pre></body></html>\n"
    )
    path_html.write_text(html, encoding="utf-8")


def export_bundle(bundle_dir: Path, manifest: dict[str, Any], files: dict[str, str]) -> dict[str, Any]:
    bundle_dir.mkdir(parents=True, exist_ok=True)
    checksums = {}
    for relative, content in files.items():
        target = bundle_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        checksums[relative] = hashlib.sha256(content.encode("utf-8")).hexdigest()
    manifest = {**manifest, "checksums": checksums}
    write_json(bundle_dir / "manifest.json", manifest)
    return manifest


def smoke_bundle(bundle_dir: Path, samples: list[dict[str, Any]]) -> dict[str, Any]:
    manifest = read_json(bundle_dir / "manifest.json")
    for relative, expected in (manifest.get("checksums") or {}).items():
        actual = hashlib.sha256((bundle_dir / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Checksum mismatch for {relative}")
    candidate = read_yaml(bundle_dir / "candidate.yaml")
    results = []
    for sample in samples:
        generated = complete(candidate, sample["input_messages"], offline=True)
        results.append({"id": sample.get("id"), "output": generated["output"]})
    suite_path = bundle_dir / "eval" / "suite.yaml"
    allowed = _allowed_values(read_yaml(suite_path)) if suite_path.exists() else set()
    invalid = [item for item in results if allowed and str(item["output"]).strip() not in allowed]
    if invalid:
        raise ValueError(f"Smoke test produced outputs outside the allowed set: {invalid[:3]}")
    return {"ok": True, "results": results, "candidate_id": manifest.get("candidate_id")}


def _candidate_cost(candidate: dict[str, Any], avg_in: float, avg_out: float, prices: dict[str, Any]) -> dict[str, Any]:
    if candidate.get("hosting") == "self_hosted":
        levels = {
            str(level): round(self_hosted_cost_per_thousand(prices, float(level)), 4)
            for level in prices["gpu"]["utilisation_levels"]
        }
        primary_level = str(candidate.get("utilisation", 0.5))
        return {"primary": levels.get(primary_level, next(iter(levels.values()))), "by_utilisation": levels, "method": "gpu"}
    model = str(candidate.get("price_model") or candidate.get("model") or "")
    hosted = hosted_cost_per_thousand(avg_in, avg_out, model, prices)
    if candidate.get("provider") == "local_rules":
        hosted = 0.0
    return {"primary": None if hosted is None else round(hosted, 4), "method": "hosted_tokens"}


def _cache_key(candidate: dict[str, Any], trace: dict[str, Any]) -> str:
    payload = json.dumps({"candidate": candidate, "trace_id": trace["id"], "input": trace["input_messages"]}, sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _cache_get(cache_dir: Path, candidate: dict[str, Any], trace: dict[str, Any]) -> dict[str, Any] | None:
    path = cache_dir / f"{_cache_key(candidate, trace)}.json"
    if path.exists():
        return read_json(path)
    return None


def _cache_put(cache_dir: Path, candidate: dict[str, Any], trace: dict[str, Any], value: dict[str, Any]) -> None:
    write_json(cache_dir / f"{_cache_key(candidate, trace)}.json", value)


def _latency_text(run: dict[str, Any]) -> str:
    latency = run.get("latency_ms") or {}
    p50 = latency.get("p50")
    p95 = latency.get("p95")
    if p50 is None:
        return "latency not recorded"
    text = f"latency p50 {p50} ms"
    if p95 is not None:
        text += f", p95 {p95} ms"
    recorded = latency.get("n")
    total = latency.get("n_rows", run.get("n"))
    if recorded is not None and total is not None and int(recorded) < int(total):
        text += f" (percentiles from {recorded} of {total} rows)"
    hardware = latency.get("hardware")
    if hardware:
        text += f" on {hardware}"
    return text


def _percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    index = min(len(values) - 1, max(0, int(round(q * (len(values) - 1)))))
    return round(values[index], 2)


def _slice_lines(by_label: dict[str, Any], worse: bool) -> str:
    parts = []
    for label, stats in by_label.items():
        delta = stats["candidate_accuracy"] - stats["baseline_accuracy"]
        if worse and stats["losses"] > stats["wins"]:
            parts.append(f"{label} ({stats['candidate_accuracy']:.3f} vs {stats['baseline_accuracy']:.3f}, n={stats['n']})")
        elif not worse and stats["wins"] > stats["losses"]:
            parts.append(f"{label} ({stats['candidate_accuracy']:.3f} vs {stats['baseline_accuracy']:.3f}, n={stats['n']})")
        elif worse and delta < 0 and stats["losses"] == stats["wins"]:
            parts.append(f"{label} ({stats['candidate_accuracy']:.3f} vs {stats['baseline_accuracy']:.3f}, n={stats['n']})")
    return "; ".join(parts[:8])


def _confusion_mistakes(confusion: dict[str, dict[str, int]]) -> str:
    parts = []
    for expected, predicted_counts in confusion.items():
        for predicted, count in predicted_counts.items():
            if expected != predicted and count:
                parts.append(f"{expected}->{predicted} {count}")
    return ", ".join(parts[:8])


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _allowed_values(suite: dict[str, Any]) -> set[str]:
    allowed: set[str] = set()
    for criterion in suite.get("criteria") or []:
        if criterion.get("type") == "allowed_values":
            allowed.update(str(item) for item in criterion.get("values") or [])
    return allowed


def _allowed_output(output: str, suite: dict[str, Any]) -> bool:
    allowed = _allowed_values(suite)
    if not allowed:
        return bool(str(output).strip())
    return str(output).strip() in allowed


def _output_type(output: str) -> str:
    text = output.strip()
    if not text:
        return "empty"
    if text.startswith("{") or text.startswith("["):
        try:
            json.loads(text)
            return "json"
        except json.JSONDecodeError:
            return "text"
    if "\n" not in text and len(text) <= 40:
        return "label"
    return "text"
