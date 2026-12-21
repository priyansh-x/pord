"""Command-line interface for the local pord loop."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import typer

from pord.baseline import build_tuning_record, parse_tuned_flag, read_tuning_ids, tuning_status
from pord.cost import load_prices
from pord.licence import check_licence
from pord.provenance import label_gate
from pord.serving import apply_measured_throughput, apply_serving_quote, throughput_record
from pord.slices import failure_slice, propose_cascade
from pord.evals import load_labels
from pord.importer import has_recorded_output, import_logs, load_mapping, traces_changed_for_task
from pord.judge import agreement_report, judge_output
from pord.monitor import compare_to_report
from pord.project import ProjectError, find_project, init_project, load_config, task_dir
from pord.providers import ProviderError
from pord.secrets import load_secrets
from pord.suggest import suggest_evals, suggest_tasks
from pord.provenance import summarise
from pord.redact import redact_trace
from pord.rollout import approve_stage, rollback
from pord.split import assert_no_leakage, make_split, split_from_tag
from pord.store import read_json, read_jsonl, read_yaml, write_json, write_jsonl, write_yaml
from pord.tasks import assign_task
from pord.train import prepare_training, run_lora
from pord.workflow import (
    annotate_serving_cost,
    blend_cascade_cost,
    evaluate_candidate,
    evaluate_imported,
    export_bundle,
    paired_against_baseline,
    profile_traces,
    recommend,
    smoke_bundle,
    write_report,
)

app = typer.Typer(no_args_is_help=True, add_completion=False, help="Prove whether a cheaper model can take over one AI task.")
bundle_app = typer.Typer(no_args_is_help=True)
app.add_typer(bundle_app, name="bundle")


def _project(project: Path | None) -> Path:
    root = project.resolve() if project else find_project()
    load_secrets(root)
    return root


@app.command()
def init(path: Path = typer.Argument(Path(".")), name: str = typer.Option("pord-project", "--name")) -> None:
    """Create a local project folder."""
    created = init_project(path, name)
    typer.echo(f"Created project at {created}")


@app.command("import")
def import_cmd(
    source: Path,
    mapping: Path | None = typer.Option(None, "--map"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Import a JSONL or CSV log and keep the original rows."""
    root = _project(project)
    traces, errors = import_logs(source, load_mapping(mapping))
    write_jsonl(root / "traces" / "normalized.jsonl", traces)
    write_json(root / "traces" / "import-errors.json", {"errors": errors, "imported": len(traces)})
    typer.echo(f"Imported {len(traces)} traces. Errors: {len(errors)}.")
    if errors:
        typer.echo(json.dumps(errors[:3], ensure_ascii=False, indent=2))
    _warn_if_reimport_changed_tasks(root, traces)
    if not traces:
        raise typer.Exit(code=1)


@app.command()
def profile(task: str | None = typer.Option(None, "--task"), project: Path | None = typer.Option(None, "--project")) -> None:
    """Show volume, languages, and cost."""
    root = _project(project)
    traces = _task_traces(root, task)
    prices = load_prices(root / "prices.yaml")
    result = profile_traces(traces, prices)
    write_json(root / "reports" / "profile.json", result)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command()
def task(
    task_id: str = typer.Option(..., "--id"),
    tag: str | None = typer.Option(None, "--tag"),
    prompt_prefix: str | None = typer.Option(None, "--prompt-prefix"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Assign traces to a task."""
    root = _project(project)
    traces = read_jsonl(root / "traces" / "normalized.jsonl")
    rules = {key: value for key, value in {"tag": tag, "prompt_prefix": prompt_prefix}.items() if value}
    selected = assign_task(traces, rules)
    folder = task_dir(root, task_id)
    write_yaml(folder / "task.yaml", {"id": task_id, "rules": rules, "output_type": "label"})
    write_jsonl(folder / "traces.jsonl", selected)
    typer.echo(f"Task {task_id}: {len(selected)} traces")


@app.command()
def labels(task_id: str = typer.Option(..., "--task"), source: Path = typer.Option(..., "--from"), project: Path | None = typer.Option(None, "--project")) -> None:
    """Import human labels from CSV with trace_id and value."""
    root = _project(project)
    with source.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    write_jsonl(task_dir(root, task_id) / "labels.jsonl", rows)
    typer.echo(f"Imported {len(rows)} labels")


@app.command()
def split(
    task_id: str = typer.Option(..., "--task"),
    seed: int = typer.Option(7, "--seed"),
    from_tag: str | None = typer.Option(None, "--from-tag"),
    time_ordered: bool = typer.Option(False, "--time-ordered"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Create train, validation, and held-out splits."""
    root = _project(project)
    folder = task_dir(root, task_id)
    traces = read_jsonl(folder / "traces.jsonl")
    if from_tag:
        result = split_from_tag(traces, from_tag)
    else:
        result = make_split(traces, seed=seed, time_ordered=time_ordered)
    assert_no_leakage(traces, result)
    write_json(folder / "split.json", result)
    typer.echo(json.dumps({"counts": result["counts"], "warnings": result["warnings"]}, indent=2))


@app.command()
def baseline(
    task_id: str = typer.Option(..., "--task"),
    config: Path | None = typer.Option(None, "--config"),
    baseline_tuned: str | None = typer.Option(None, "--baseline-tuned"),
    tuning_note: str = typer.Option("", "--tuning-note"),
    tuning_ids: Path | None = typer.Option(None, "--tuning-ids"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Score the current model. Use recorded log outputs, or call a configured endpoint."""
    root = _project(project)
    folder = task_dir(root, task_id)
    if config:
        candidate = read_yaml(config)
        candidate["id"] = "baseline"
        candidate.setdefault("type", "baseline")
    else:
        traces = read_jsonl(folder / "traces.jsonl")
        split = read_json(folder / "split.json")
        _require_recorded_outputs(traces, split["splits"]["heldout"])
        model = _majority_model(traces)
        candidate = {
            "id": "baseline",
            "type": "baseline",
            "provider": "recorded",
            "model": model,
            "price_model": model,
        }
    try:
        _record_baseline_tuning(folder, candidate, baseline_tuned, tuning_note, tuning_ids)
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    run = _run_candidate(root, task_id, candidate)
    typer.echo(f"Baseline quality {run['quality']['mean']:.3f} on {run['n']} held-out examples")


@app.command("candidates")
def candidates_run(
    task_id: str = typer.Option(..., "--task"),
    config: Path = typer.Option(..., "--config"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Evaluate cheaper candidates on the same held-out set."""
    root = _project(project)
    config_data = read_yaml(config)
    for candidate in config_data.get("candidates") or []:
        run = _run_candidate(root, task_id, candidate)
        typer.echo(f"{candidate['id']}: quality {run['quality']['mean']:.3f}")


@app.command("import-run")
def import_run(
    task_id: str = typer.Option(..., "--task"),
    source: Path = typer.Option(..., "--from"),
    config: Path = typer.Option(..., "--config"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Score outputs from another machine, such as a Colab GPU, on the held-out set."""
    root = _project(project)
    folder = task_dir(root, task_id)
    candidate = read_yaml(config)
    if not candidate.get("id"):
        raise typer.BadParameter("The candidate config needs an id.")
    outputs = {}
    for row in read_jsonl(source):
        trace_id = str(row.get("trace_id") or row.get("id") or "")
        if not trace_id:
            raise typer.BadParameter("Each imported row needs trace_id and output.")
        outputs[trace_id] = row
    traces = read_jsonl(folder / "traces.jsonl")
    split = read_json(folder / "split.json")
    suite = _load_task_suite(folder)
    labels = _load_task_labels(folder)
    _require_labels_for_suite(suite, split["splits"]["heldout"], labels, traces)
    prices = load_prices(root / "prices.yaml")
    try:
        run = evaluate_imported(
            traces,
            split["splits"]["heldout"],
            outputs,
            candidate,
            suite,
            labels,
            prices,
        )
    except ValueError as exc:
        raise typer.BadParameter(str(exc)) from exc
    write_json(folder / "runs" / f"{candidate['id']}.json", run)
    existing = read_yaml(folder / "candidates.yaml") if (folder / "candidates.yaml").exists() else {"candidates": []}
    others = [item for item in existing.get("candidates", []) if item["id"] != candidate["id"]]
    write_yaml(folder / "candidates.yaml", {"candidates": [*others, candidate]})
    typer.echo(f"{candidate['id']}: quality {run['quality']['mean']:.3f} on {run['n']} held-out examples")


@app.command("serving-cost")
def serving_cost(
    task_id: str = typer.Option(..., "--task"),
    hourly_inr: float = typer.Option(..., "--hourly-inr"),
    requests_per_second: float = typer.Option(..., "--requests-per-second"),
    utilisation: float = typer.Option(0.5, "--utilisation"),
    note: str = typer.Option("", "--note"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Record the GPU quote used for the serving-cost decision."""
    root = _project(project)
    folder = task_dir(root, task_id)
    write_yaml(
        folder / "serving.yaml",
        {
            "hourly_inr": hourly_inr,
            "requests_per_second": requests_per_second,
            "utilisation": utilisation,
            "note": note,
        },
    )
    typer.echo(f"Saved serving quote for {task_id}. Re-run pord report to apply it.")


@app.command()
def provenance(
    task_id: str = typer.Option(..., "--task"),
    rows: str = typer.Option(..., "--rows"),
    labels: str = typer.Option(..., "--labels"),
    licence: str = typer.Option("", "--licence"),
    source: str = typer.Option("", "--source"),
    human_checked: int = typer.Option(0, "--human-checked"),
    human_agreed: int = typer.Option(0, "--human-agreed"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Record whether task rows and labels are real, synthetic, or model-written."""
    if rows not in {"real", "synthetic", "mixed", "unknown"}:
        raise typer.BadParameter("--rows must be real, synthetic, mixed, or unknown")
    if labels not in {"human", "model", "mixed", "unknown"}:
        raise typer.BadParameter("--labels must be human, model, mixed, or unknown")
    root = _project(project)
    write_yaml(
        task_dir(root, task_id) / "provenance.yaml",
        {
            "rows": rows,
            "labels": labels,
            "licence": licence,
            "source": source,
            "human_checked": human_checked,
            "human_agreed": human_agreed,
        },
    )
    gate = label_gate(read_yaml(task_dir(root, task_id) / "provenance.yaml"))
    typer.echo(gate.get("reason") or "Provenance recorded.")


@app.command()
def report(
    task_id: str = typer.Option(..., "--task"),
    include_examples: bool = typer.Option(True, "--examples/--no-examples"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Write the comparison report and recommendation."""
    root = _project(project)
    _require_heldout_labels(root, task_id)
    _require_runs_match_labels(root, task_id)
    payload = _report_payload(root, task_id)
    folder = task_dir(root, task_id) / "reports"
    write_report(folder / "report.md", folder / "report.html", payload, include_examples)
    write_json(folder / "recommendation.json", payload["recommendation"])
    typer.echo(payload["recommendation"]["summary"])
    typer.echo(str(folder / "report.md"))


@app.command()
def train(
    task_id: str = typer.Option(..., "--task"),
    base_model: str = typer.Option(..., "--base"),
    confirm_frontier_training: bool = typer.Option(False, "--confirm-frontier-training"),
    max_steps: int = typer.Option(20, "--max-steps"),
    prepare_only: bool = typer.Option(False, "--prepare-only"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Check provenance and, when libraries are installed, train a LoRA adapter."""
    root = _project(project)
    config = load_config(root)
    folder = task_dir(root, task_id)
    traces = read_jsonl(folder / "traces.jsonl")
    split = read_json(folder / "split.json")
    labels = load_labels(read_jsonl(folder / "labels.jsonl"))
    output_dir = folder / "training"
    try:
        gate = prepare_training(
            traces,
            split["splits"]["train"],
            split["splits"]["validation"],
            split["splits"]["heldout"],
            str(config.get("training_policy", "warn")),
            confirm_frontier_training,
            output_dir,
        )
    except PermissionError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(gate["message"])
    if prepare_only:
        typer.echo(f"Training data prepared in {output_dir}")
        return
    by_id = {trace["id"]: trace for trace in traces}
    train_rows = [_train_row(by_id[trace_id], labels) for trace_id in split["splits"]["train"]]
    validation_rows = [_train_row(by_id[trace_id], labels) for trace_id in split["splits"]["validation"]]
    try:
        result = run_lora(base_model, train_rows, validation_rows, output_dir, max_steps=max_steps)
    except RuntimeError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=3) from exc
    typer.echo(json.dumps(result, indent=2))


@bundle_app.command("export")
def bundle_export(
    task_id: str = typer.Option(..., "--task"),
    candidate_id: str = typer.Option(..., "--candidate"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Export an approved candidate as a local bundle."""
    root = _project(project)
    folder = task_dir(root, task_id)
    recommendation = read_json(folder / "reports" / "recommendation.json")
    if recommendation.get("candidate_id") != candidate_id:
        raise typer.BadParameter("Export requires the candidate named in the recommendation.")
    config = read_yaml(folder / "candidates.yaml")
    candidate = next(item for item in config["candidates"] if item["id"] == candidate_id)
    suite = read_yaml(folder / "eval.yaml")
    split = read_json(folder / "split.json")
    traces = read_jsonl(folder / "traces.jsonl")
    provenance = summarise(traces, split["splits"]["train"])
    bundle_dir = root / "bundles" / f"{task_id}-{candidate_id}"
    report_text = (folder / "reports" / "report.md").read_text(encoding="utf-8")
    manifest = export_bundle(
        bundle_dir,
        {
            "task_id": task_id,
            "candidate_id": candidate_id,
            "eval_version": suite.get("version"),
            "licence_notes": candidate.get("licence", "Record the base model licence before deployment."),
            "contains_customer_examples": False,
        },
        {
            "candidate.yaml": _yaml_text(candidate),
            "prompt/template.txt": str(candidate.get("system_prompt") or ""),
            "schema/output.json": json.dumps({"allowed_values": sorted(_allowed_from_suite(suite))}, indent=2) + "\n",
            "model/reference.json": json.dumps(
                {
                    "model": candidate.get("model"),
                    "adapter": candidate.get("adapter"),
                    "base_model": candidate.get("base_model"),
                },
                indent=2,
            )
            + "\n",
            "eval/suite.yaml": _yaml_text(suite),
            "eval/heldout.json": json.dumps(_heldout_summary(folder, candidate_id), indent=2) + "\n",
            "provenance.json": json.dumps(provenance, indent=2) + "\n",
            "REPORT.md": report_text,
            "deploy/README.md": _deploy_readme(candidate),
            "deploy/vllm.md": _vllm_readme(candidate),
        },
    )
    typer.echo(f"Wrote {bundle_dir}")
    typer.echo(f"Checksums: {len(manifest['checksums'])}")


@bundle_app.command("smoke")
def bundle_smoke(
    bundle: Path = typer.Option(..., "--bundle"),
    task_id: str = typer.Option(..., "--task"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Check bundle checksums and run a few sample inputs."""
    root = _project(project)
    traces = read_jsonl(task_dir(root, task_id) / "traces.jsonl")[:3]
    result = smoke_bundle(bundle, traces)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command()
def offline(mode: str = typer.Argument(...), project: Path | None = typer.Option(None, "--project")) -> None:
    """Turn offline mode on or off. On refuses configured network calls."""
    if mode not in {"on", "off"}:
        raise typer.BadParameter("Use `pord offline on` or `pord offline off`.")
    root = _project(project)
    config = load_config(root)
    config["offline"] = mode == "on"
    write_yaml(root / "pord.yaml", config)
    typer.echo(f"Offline mode is {mode}.")


@app.command()
def redact(task_id: str = typer.Option(..., "--task"), project: Path | None = typer.Option(None, "--project")) -> None:
    """Write a redacted copy of task traces. Review it before sharing."""
    root = _project(project)
    folder = task_dir(root, task_id)
    traces = read_jsonl(folder / "traces.jsonl")
    write_jsonl(folder / "traces.redacted.jsonl", [redact_trace(trace) for trace in traces])
    typer.echo(f"Wrote {folder / 'traces.redacted.jsonl'}. Automatic redaction is incomplete; review it before sharing.")


@app.command()
def review(
    task_id: str = typer.Option(..., "--task"),
    port: int = typer.Option(8765, "--port"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Open a local review screen for human labels."""
    from pord.review import serve_review

    serve_review(_project(project), task_id, port=port)


@app.command("rollout")
def rollout_cmd(
    task_id: str = typer.Option(..., "--task"),
    stage: str = typer.Option(..., "--stage"),
    approved_by: str = typer.Option(..., "--by"),
    evidence: str = typer.Option("held-out report", "--evidence"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Record approval for a rollout stage. This does not start the proxy."""
    root = _project(project)
    updated = approve_stage(task_dir(root, task_id) / "rollout.yaml", stage, approved_by, evidence)
    typer.echo(json.dumps(updated, indent=2))


@app.command("rollback")
def rollback_cmd(
    task_id: str = typer.Option(..., "--task"),
    approved_by: str = typer.Option(..., "--by"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Return the task to the previous approved route."""
    root = _project(project)
    updated = rollback(task_dir(root, task_id) / "rollout.yaml", approved_by)
    typer.echo(json.dumps(updated, indent=2))


@app.command()
def proxy(
    task_id: str = typer.Option(..., "--task"),
    port: int = typer.Option(8787, "--port"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Serve the local rollout proxy. It writes traces only to this project."""
    from pord.proxy import serve_proxy

    root = _project(project)
    routes = task_dir(root, task_id) / "routes.yaml"
    if not routes.exists():
        raise typer.BadParameter(f"Missing {routes}. Add baseline and candidate routes first.")
    serve_proxy(root, task_id, port=port)


@app.command("suggest-tasks")
def suggest_tasks_cmd(project: Path | None = typer.Option(None, "--project")) -> None:
    """Suggest task groups from routes or system prompts. Confirm them before use."""
    root = _project(project)
    traces = read_jsonl(root / "traces" / "normalized.jsonl")
    typer.echo(json.dumps(suggest_tasks(traces), ensure_ascii=False, indent=2))


@app.command("suggest-evals")
def suggest_evals_cmd(task_id: str = typer.Option(..., "--task"), project: Path | None = typer.Option(None, "--project")) -> None:
    """Suggest an eval suite from sampled outputs. Confirm it before scoring."""
    root = _project(project)
    traces = read_jsonl(task_dir(root, task_id) / "traces.jsonl")
    suggestion = suggest_evals(traces)
    write_yaml(task_dir(root, task_id) / "eval.suggested.yaml", suggestion)
    typer.echo(json.dumps(suggestion, ensure_ascii=False, indent=2))


@app.command("shadow-compare")
def shadow_compare(task_id: str = typer.Option(..., "--task"), project: Path | None = typer.Option(None, "--project")) -> None:
    """Compare logged shadow outputs with the baseline using the eval suite."""
    from pord.shadow import compare_shadow

    root = _project(project)
    result = compare_shadow(task_dir(root, task_id))
    write_json(task_dir(root, task_id) / "reports" / "shadow.json", result)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("language-check")
def language_check(
    task_id: str = typer.Option(..., "--task"),
    source: Path = typer.Option(..., "--from"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Compare heuristic language labels with a CSV of human language labels."""
    from pord.language_check import check_language_labels

    root = _project(project)
    folder = task_dir(root, task_id)
    traces = read_jsonl(folder / "traces.jsonl")
    with source.open(encoding="utf-8", newline="") as handle:
        human = {
            str(row.get("trace_id") or row.get("id")): str(row.get("language") or row.get("value")).strip()
            for row in csv.DictReader(handle)
            if row.get("language") or row.get("value")
        }
    result = check_language_labels(traces, human)
    write_json(folder / "reports" / "language-check.json", result)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("judge-check")
def judge_check(
    task_id: str = typer.Option(..., "--task"),
    limit: int = typer.Option(20, "--limit"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Check judge agreement with human labels on a held-out sample."""
    root = _project(project)
    folder = task_dir(root, task_id)
    suite = read_yaml(folder / "eval.yaml")
    if not any(item.get("type") == "judge" for item in suite.get("criteria") or []):
        raise typer.BadParameter("This eval suite has no judge criteria.")
    traces = {trace["id"]: trace for trace in read_jsonl(folder / "traces.jsonl")}
    labels = load_labels(read_jsonl(folder / "labels.jsonl"))
    split = read_json(folder / "split.json")
    baseline = read_json(folder / "runs" / "baseline.json")
    offline = bool(load_config(root).get("offline"))
    rows = []
    for row in baseline["rows"][:limit]:
        trace = traces[row["trace_id"]]
        expected = labels.get(row["trace_id"])
        if expected is None:
            continue
        try:
            verdicts = judge_output(suite, trace, row["output"], offline=offline)
        except ProviderError as exc:
            raise typer.BadParameter(str(exc)) from exc
        judge_passed = all(item.get("passed") for item in verdicts.values()) if verdicts else False
        rows.append(
            {
                "trace_id": row["trace_id"],
                "language": row.get("language"),
                "judge_passed": judge_passed,
                "human_passed": str(row["output"]).strip() == expected,
            }
        )
    result = agreement_report(rows)
    write_json(folder / "reports" / "judge-agreement.json", result)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command()
def monitor(
    task_id: str = typer.Option(..., "--task"),
    source: Path = typer.Option(..., "--from"),
    mapping: Path | None = typer.Option(None, "--map"),
    labels_path: Path | None = typer.Option(None, "--labels"),
    candidate_id: str = typer.Option("baseline", "--candidate"),
    project: Path | None = typer.Option(None, "--project"),
) -> None:
    """Score new traces and flag quality or cost changes against the last run."""
    root = _project(project)
    folder = task_dir(root, task_id)
    previous_path = folder / "runs" / f"{candidate_id}.json"
    if not previous_path.exists():
        raise typer.BadParameter(f"No saved run for {candidate_id}.")
    traces, errors = import_logs(source, load_mapping(mapping))
    if errors:
        typer.echo(json.dumps(errors[:3], ensure_ascii=False, indent=2))
    if labels_path:
        with labels_path.open(encoding="utf-8", newline="") as handle:
            labels = load_labels(list(csv.DictReader(handle)))
    else:
        labels = load_labels(read_jsonl(folder / "labels.jsonl"))
    if candidate_id == "baseline":
        candidate = {
            "id": "baseline",
            "type": "baseline",
            "provider": "recorded",
            "model": _majority_model(traces),
            "price_model": _majority_model(traces),
        }
    else:
        config = read_yaml(folder / "candidates.yaml")
        candidate = next(item for item in config["candidates"] if item["id"] == candidate_id)
    suite = read_yaml(folder / "eval.yaml")
    prices = load_prices(root / "prices.yaml")
    offline = bool(load_config(root).get("offline"))
    current = evaluate_candidate(
        traces,
        [trace["id"] for trace in traces],
        candidate,
        suite,
        labels,
        prices,
        offline,
        folder / "cache",
    )
    previous = read_json(previous_path)
    result = compare_to_report(previous, current, float(suite.get("tolerance", 0.02)))
    result["import_errors"] = len(errors)
    result["candidate_id"] = candidate_id
    write_json(folder / "reports" / "monitor.json", result)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command()
def demo(path: Path = typer.Option(Path("examples/ticket-classification/.pord-demo"), "--path")) -> None:
    """Run the offline example loop on synthetic ticket logs."""
    from pord.demo import run_demo

    report_path = run_demo(path)
    typer.echo(f"Demo report: {report_path}")


def _record_baseline_tuning(
    folder: Path,
    candidate: dict,
    baseline_tuned: str | None,
    tuning_note: str,
    tuning_ids_path: Path | None,
) -> None:
    tuned = parse_tuned_flag(baseline_tuned)
    if tuned is None and "baseline_tuned" in candidate:
        tuned = parse_tuned_flag(candidate.get("baseline_tuned"))
    note = tuning_note or str(candidate.get("baseline_tuning_note") or candidate.get("tuning_note") or "")
    ids: list[str] = []
    if tuning_ids_path:
        ids = read_tuning_ids(tuning_ids_path)
    elif candidate.get("tuning_ids"):
        ids = [str(item) for item in candidate.get("tuning_ids") or []]
    split = read_json(folder / "split.json") if (folder / "split.json").exists() else None
    if tuned is None and not note and not ids:
        existing = folder / "baseline-tuning.yaml"
        if existing.exists():
            return
        write_yaml(existing, {"baseline_tuned": None, "note": "", "tuning_ids": []})
        return
    record = build_tuning_record(tuned, note, ids, split)
    write_yaml(folder / "baseline-tuning.yaml", record)
    candidate["baseline_tuned"] = record["baseline_tuned"]
    candidate["baseline_tuning_note"] = record["note"]


def _run_candidate(root: Path, task_id: str, candidate: dict) -> dict:
    folder = task_dir(root, task_id)
    if candidate.get("provider") != "recorded":
        existing = read_yaml(folder / "candidates.yaml") if (folder / "candidates.yaml").exists() else {"candidates": []}
        others = [item for item in existing.get("candidates", []) if item["id"] != candidate["id"]]
        write_yaml(folder / "candidates.yaml", {"candidates": [*others, candidate]})
    traces = read_jsonl(folder / "traces.jsonl")
    split = read_json(folder / "split.json")
    suite = _load_task_suite(folder)
    labels = _load_task_labels(folder)
    _require_labels_for_suite(suite, split["splits"]["heldout"], labels, traces)
    prices = load_prices(root / "prices.yaml")
    offline = bool(load_config(root).get("offline"))
    run = evaluate_candidate(
        traces,
        split["splits"]["heldout"],
        candidate,
        suite,
        labels,
        prices,
        offline,
        folder / "cache",
    )
    write_json(folder / "runs" / f"{candidate['id']}.json", run)
    return run


def _load_task_suite(folder: Path) -> dict:
    path = folder / "eval.yaml"
    if not path.exists():
        raise typer.BadParameter(
            f"Missing {path.name} in the task folder. Copy the eval checks there before scoring."
        )
    return read_yaml(path)


def _load_task_labels(folder: Path) -> dict[str, str]:
    path = folder / "labels.jsonl"
    if not path.exists():
        raise typer.BadParameter("Missing labels.jsonl. Import human labels before scoring.")
    return load_labels(read_jsonl(path))


def _suite_needs_labels(suite: dict) -> bool:
    return any(item.get("type") == "label_match" for item in suite.get("criteria") or [])


def _suite_needs_records(suite: dict) -> bool:
    return any(item.get("type") == "json_record" for item in suite.get("criteria") or [])


def _require_labels_for_suite(
    suite: dict,
    heldout_ids: list[str],
    labels: dict[str, str],
    traces: list[dict] | None = None,
) -> None:
    if _suite_needs_labels(suite):
        missing = [trace_id for trace_id in heldout_ids if not labels.get(trace_id)]
        if missing:
            raise typer.BadParameter(
                f"{len(missing)} held-out examples have no human label. First missing id: {missing[0]}. "
                "Label the held-out set before scoring."
            )
    if not _suite_needs_records(suite):
        return
    from pord.evals import expected_record

    by_id = {trace["id"]: trace for trace in traces or []}
    missing_records = []
    for trace_id in heldout_ids:
        trace = by_id.get(trace_id) or {"id": trace_id}
        if expected_record(trace, labels) is None:
            missing_records.append(trace_id)
    if missing_records:
        raise typer.BadParameter(
            f"{len(missing_records)} held-out examples have no expected JSON record. "
            f"First missing id: {missing_records[0]}. "
            "Add a human label or a mapped reference field before scoring."
        )


def _require_heldout_labels(root: Path, task_id: str) -> None:
    folder = task_dir(root, task_id)
    suite = _load_task_suite(folder)
    split = read_json(folder / "split.json")
    labels = _load_task_labels(folder)
    traces = read_jsonl(folder / "traces.jsonl")
    _require_labels_for_suite(suite, split["splits"]["heldout"], labels, traces)


def _require_runs_match_labels(root: Path, task_id: str) -> None:
    folder = task_dir(root, task_id)
    labels = _load_task_labels(folder)
    for path in sorted((folder / "runs").glob("*.json")):
        run = read_json(path)
        for row in run.get("rows") or []:
            current = labels.get(row["trace_id"])
            if row.get("label") != current:
                raise typer.BadParameter(
                    f"Labels changed after {path.stem} was scored. Re-run the baseline and the candidates before the report."
                )


def _report_payload(root: Path, task_id: str) -> dict:
    folder = task_dir(root, task_id)
    runs = []
    for path in sorted((folder / "runs").glob("*.json")):
        runs.append(read_json(path))
    baseline = next(run for run in runs if run["candidate_id"] == "baseline")
    suite = read_yaml(folder / "eval.yaml")
    prices = load_prices(root / "prices.yaml")
    split = read_json(folder / "split.json")
    from pord.metrics import classification_report, extraction_report

    traces = {trace["id"]: trace for trace in read_jsonl(folder / "traces.jsonl")}
    labels = _load_task_labels(folder)
    wants_records = _suite_needs_records(suite)
    wants_labels = _suite_needs_labels(suite)
    for run in runs:
        if run.get("rows"):
            if wants_labels or not wants_records:
                run["classification"] = classification_report(run["rows"])
            if wants_records:
                run["extraction"] = extraction_report(run["rows"], traces, suite, labels)
        if run["candidate_id"] == "baseline":
            continue
        run["paired_difference"] = paired_against_baseline(baseline, run)
        run["cost_inr_per_thousand"] = blend_cascade_cost(baseline, run)
    baseline_cost = (baseline.get("cost_inr_per_thousand") or {}).get("primary")
    for run in runs:
        run["cost_inr_per_thousand"] = annotate_serving_cost(run, prices, baseline_cost)
    saved_for_cost = {}
    if (folder / "candidates.yaml").exists():
        saved_for_cost = {item["id"]: item for item in read_yaml(folder / "candidates.yaml").get("candidates") or []}
    for run in runs:
        record = throughput_record(run) or throughput_record(saved_for_cost.get(run["candidate_id"]))
        if record:
            run["measured_throughput"] = record
            run["cost_inr_per_thousand"] = apply_measured_throughput(run, record)
    baseline_cost_note = _baseline_cost_note(baseline, prices)
    quote = read_yaml(folder / "serving.yaml") if (folder / "serving.yaml").exists() else None
    if quote:
        for run in runs:
            run["cost_inr_per_thousand"] = apply_serving_quote(run, quote)
        baseline_cost = (baseline.get("cost_inr_per_thousand") or {}).get("primary")
    config = load_config(root)
    intended_use = str(config.get("intended_use") or "commercial")
    saved_candidates = {}
    if (folder / "candidates.yaml").exists():
        saved_candidates = {item["id"]: item for item in read_yaml(folder / "candidates.yaml").get("candidates") or []}
    cascade_proposals = []
    for run in runs:
        if run["candidate_id"] == "baseline":
            continue
        saved = saved_candidates.get(run["candidate_id"]) or {}
        run["licence"] = run.get("licence") or saved.get("licence")
        run["commercial_use"] = run.get("commercial_use") or saved.get("commercial_use")
        run["licence_check"] = check_licence(run, intended_use)
        if run.get("rows") and baseline.get("rows"):
            run["failure_slice"] = failure_slice(baseline, run)
            cascade_proposals.append(propose_cascade(baseline, run, suite))
    provenance_path = folder / "provenance.yaml"
    provenance_gate = label_gate(read_yaml(provenance_path) if provenance_path.exists() else None)
    tuning_path = folder / "baseline-tuning.yaml"
    tuning_record = read_yaml(tuning_path) if tuning_path.exists() else None
    if tuning_record is None:
        tuning_record = {
            "baseline_tuned": baseline.get("baseline_tuned"),
            "note": baseline.get("baseline_tuning_note") or "",
        }
    status = tuning_status(tuning_record)
    recommendation = recommend(
        baseline,
        runs,
        float(suite.get("tolerance", 0.02)),
        int(suite.get("min_language_n", 20)),
        suite.get("max_latency_p95_ms"),
        provenance_gate,
    )
    disagreements = []
    winner = recommendation.get("candidate_id")
    compare = next((run for run in runs if run["candidate_id"] == winner), None)
    if compare is None:
        compare = next((run for run in runs if run["candidate_id"] != "baseline"), None)
    if compare:
        base_rows = {row["trace_id"]: row for row in baseline["rows"]}
        for row in compare["rows"]:
            base = base_rows[row["trace_id"]]
            if base["output"] != row["output"]:
                disagreements.append(
                    {
                        "trace_id": row["trace_id"],
                        "language": row["language"],
                        "baseline": base["output"],
                        "candidate": row["output"],
                        "label": row["label"],
                    }
                )
    public_runs = [{key: value for key, value in run.items() if key != "rows"} for run in runs]
    return {
        "task_id": task_id,
        "eval_version": suite.get("version"),
        "heldout_n": len(split["splits"]["heldout"]),
        "price_table_as_of": prices.get("as_of"),
        "usd_inr": prices.get("usd_inr"),
        "baseline_cost_note": baseline_cost_note,
        "runs": public_runs,
        "recommendation": recommendation,
        "warnings": [*(split.get("warnings") or []), *(provenance_gate.get("warnings") or [])],
        "baseline_tuned": status,
        "baseline_tuning_note": (tuning_record or {}).get("note") or "",
        "provenance": provenance_gate,
        "cascade_proposals": cascade_proposals,
        "serving_quote": quote,
        "disagreements": disagreements[:20],
    }


def _task_traces(root: Path, task_id: str | None) -> list[dict]:
    if task_id:
        return read_jsonl(task_dir(root, task_id) / "traces.jsonl")
    return read_jsonl(root / "traces" / "normalized.jsonl")


def _warn_if_reimport_changed_tasks(root: Path, traces: list[dict]) -> None:
    tasks_root = root / "tasks"
    if not tasks_root.exists():
        return
    for folder in sorted(path for path in tasks_root.iterdir() if path.is_dir()):
        task_path = folder / "traces.jsonl"
        if not task_path.exists():
            continue
        if traces_changed_for_task(read_jsonl(task_path), traces):
            typer.echo(
                f"Re-import changed rows already in task {folder.name}. Run `pord task` again."
            )


def _require_recorded_outputs(traces: list[dict], heldout_ids: list[str]) -> None:
    by_id = {trace["id"]: trace for trace in traces}
    missing = [trace_id for trace_id in heldout_ids if not has_recorded_output(by_id[trace_id])]
    if missing:
        raise typer.BadParameter(
            f"{len(missing)} held-out examples have no recorded output. First missing id: {missing[0]}. "
            "pord baseline without --config needs recorded outputs. "
            "Score the current model with pord baseline --config, or import the recorded outputs."
        )


def _baseline_cost_note(baseline: dict, prices: dict) -> str | None:
    model = str(baseline.get("model") or "").strip()
    if not model or model == "unknown":
        return (
            "The baseline model is unknown. Cost cannot be compared until the export or mapping names the current model."
        )
    table = (prices.get("models") or {}).get(model)
    if table is None:
        return (
            f"The baseline model {model} is missing from the price table. "
            "Cost cannot be compared until that model has a price."
        )
    return None


def _majority_model(traces: list[dict]) -> str:
    counts: dict[str, int] = {}
    for trace in traces:
        counts[str(trace.get("model"))] = counts.get(str(trace.get("model")), 0) + 1
    return sorted(counts, key=lambda key: (-counts[key], key))[0]


def _train_row(trace: dict, labels: dict[str, str]) -> dict:
    target = labels.get(trace["id"])
    if not target:
        raise typer.BadParameter(f"Missing label for {trace['id']}")
    return {"input_messages": trace["input_messages"], "target": target}


def _yaml_text(data: dict) -> str:
    import yaml

    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)


def _heldout_summary(folder: Path, candidate_id: str) -> dict:
    recommendation = read_json(folder / "reports" / "recommendation.json")
    baseline = read_json(folder / "runs" / "baseline.json")
    candidate = read_json(folder / "runs" / f"{candidate_id}.json")
    return {
        "candidate_id": candidate_id,
        "recommendation": recommendation.get("decision"),
        "baseline_quality": baseline["quality"]["mean"],
        "candidate_quality": candidate["quality"]["mean"],
        "heldout_n": candidate["n"],
        "cost_inr_per_thousand": candidate["cost_inr_per_thousand"].get("primary"),
        "contains_customer_examples": False,
    }


def _allowed_from_suite(suite: dict) -> set[str]:
    values: set[str] = set()
    for criterion in suite.get("criteria") or []:
        if criterion.get("type") == "allowed_values":
            values.update(str(item) for item in criterion.get("values") or [])
    return values


def _vllm_readme(candidate: dict) -> str:
    model = candidate.get("base_model") or candidate.get("model") or "MODEL_ID"
    adapter = candidate.get("adapter")
    lines = [
        "# Serve with vLLM",
        "",
        "This is one serving target. Check the model licence before deployment.",
        "",
        "```bash",
        f"vllm serve {model} \\",
    ]
    if adapter:
        lines.append("  --enable-lora \\")
        lines.append(f"  --lora-modules {candidate.get('id', 'adapter')}={adapter}")
    else:
        lines[-1] = lines[-1].rstrip(" \\")
    lines.extend(["```", "", "Point the application at the server's OpenAI-compatible `/v1` endpoint.", ""])
    return "\n".join(lines)


def _deploy_readme(candidate: dict) -> str:
    return (
        "# Deploy this bundle\n\n"
        "Version 0 exports the candidate definition, eval suite, provenance summary, and report.\n"
        "Serve the chosen model behind an OpenAI-compatible endpoint, then point the application at that endpoint.\n"
        "Keep the previous model available as fallback.\n\n"
        f"Candidate provider: {candidate.get('provider')}\n"
        f"Model: {candidate.get('model', 'local')}\n"
    )


def main() -> None:
    try:
        app()
    except ProjectError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    main()
