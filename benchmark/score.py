"""Import saved outputs through Pord and write the benchmark tables."""

from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BENCH = Path(__file__).resolve().parent
WORK = Path("/tmp/pord-benchmark")
EXAMPLE = ROOT / "examples" / "hinglish-support"

CONFIGS = {
    "gemini-3.5-flash-lite": {
        "id": "baseline",
        "type": "baseline",
        "provider": "imported",
        "model": "gemini-3.5-flash-lite",
        "price_model": "gemini-3.5-flash-lite",
        "hosting": "hosted",
        "licence": "Gemini API terms",
        "serving_hardware": "hosted by Gemini API",
    },
    "keyword-rules": {
        "id": "keyword-rules",
        "type": "prompt_variant",
        "provider": "imported",
        "model": "local-rules",
        "price_model": "local-rules",
        "licence": "local rules written for this public practice set",
        "serving_hardware": "local CPU",
    },
    "smollm-local": {
        "id": "smollm-local",
        "type": "existing_model",
        "provider": "imported",
        "model": "HuggingFaceTB/SmolLM2-135M-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen-0.5b": {
        "id": "qwen-0.5b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen2.5-0.5B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen-1.5b": {
        "id": "qwen-1.5b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen2.5-1.5B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "sarvam-1": {
        "id": "sarvam-1",
        "type": "existing_model",
        "provider": "imported",
        "model": "sarvamai/sarvam-1",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Sarvam AI Research License. Commercial use needs written permission from Sarvam AI.",
        "serving_hardware": "local CPU",
    },
    "bharat-tiny-v2": {
        "id": "bharat-tiny-v2",
        "type": "existing_model",
        "provider": "imported",
        "model": "eulogik/Bharat-Tiny-LLM-v2",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "bharat-tiny-v3": {
        "id": "bharat-tiny-v3",
        "type": "existing_model",
        "provider": "imported",
        "model": "eulogik/Bharat-Tiny-LLM-v3",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen3-4b": {
        "id": "qwen3-4b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3-4B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "Colab Tesla T4",
    },
    "qwen3-8b-4bit": {
        "id": "qwen3-8b-4bit",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3-8B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "Colab Tesla T4",
    },
    "qwen3-8b-lora": {
        "id": "qwen3-8b-lora",
        "type": "trained",
        "provider": "imported",
        "model": "Qwen/Qwen3-8B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0 base model, QLoRA adapter trained on the public synthetic labels",
        "serving_hardware": "Colab Tesla T4",
    },
    "gemma-4-26b-a4b-it": {
        "id": "gemma-4-26b-a4b-it",
        "type": "existing_model",
        "provider": "imported",
        "model": "gemma-4-26b-a4b-it",
        "hosting": "hosted",
        "licence": "Apache-2.0",
        "serving_hardware": "hosted by Gemini API",
    },
    "gemma-4-31b-it": {
        "id": "gemma-4-31b-it",
        "type": "existing_model",
        "provider": "imported",
        "model": "gemma-4-31b-it",
        "hosting": "hosted",
        "licence": "Apache-2.0",
        "serving_hardware": "hosted by Gemini API",
    },
    "gemini-3.1-flash-lite": {
        "id": "gemini-3.1-flash-lite",
        "type": "existing_model",
        "provider": "imported",
        "model": "gemini-3.1-flash-lite",
        "price_model": "gemini-3.1-flash-lite",
        "hosting": "hosted",
        "licence": "Gemini API terms",
        "serving_hardware": "hosted by Gemini API",
    },
    "smollm-360m": {
        "id": "smollm-360m",
        "type": "existing_model",
        "provider": "imported",
        "model": "HuggingFaceTB/SmolLM2-360M-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen3-0.6b": {
        "id": "qwen3-0.6b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3-0.6B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "tinyllama-1.1b": {
        "id": "tinyllama-1.1b",
        "type": "existing_model",
        "provider": "imported",
        "model": "TinyLlama/TinyLlama-1.1B-Chat-v1.0",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen3.5-0.8b": {
        "id": "qwen3.5-0.8b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3.5-0.8B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "smollm-1.7b": {
        "id": "smollm-1.7b",
        "type": "existing_model",
        "provider": "imported",
        "model": "HuggingFaceTB/SmolLM2-1.7B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen3-1.7b": {
        "id": "qwen3-1.7b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3-1.7B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-3.3-2b": {
        "id": "granite-3.3-2b",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-3.3-2b-instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen3.5-2b": {
        "id": "qwen3.5-2b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen3.5-2B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen2.5-3b": {
        "id": "qwen2.5-3b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen2.5-3B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Qwen RESEARCH LICENSE AGREEMENT",
        "serving_hardware": "local CPU",
    },
    "phi-3.5-mini": {
        "id": "phi-3.5-mini",
        "type": "existing_model",
        "provider": "imported",
        "model": "microsoft/Phi-3.5-mini-instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "MIT",
        "serving_hardware": "local CPU",
    },
    "granite-4.0-h-350m": {
        "id": "granite-4.0-h-350m",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.0-h-350m",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "minicpm5-1b": {
        "id": "minicpm5-1b",
        "type": "existing_model",
        "provider": "imported",
        "model": "openbmb/MiniCPM5-1B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-4.0-h-1b": {
        "id": "granite-4.0-h-1b",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.0-h-1b",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-4.0-1b": {
        "id": "granite-4.0-1b",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.0-1b",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "qwen2.5-coder-1.5b": {
        "id": "qwen2.5-coder-1.5b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Qwen/Qwen2.5-Coder-1.5B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "falcon3-1b": {
        "id": "falcon3-1b",
        "type": "existing_model",
        "provider": "imported",
        "model": "tiiuae/Falcon3-1B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "TII Falcon-LLM License 2.0",
        "serving_hardware": "local CPU",
    },
    "navarasa-2b": {
        "id": "navarasa-2b",
        "type": "existing_model",
        "provider": "imported",
        "model": "Telugu-LLM-Labs/Indic-gemma-2b-finetuned-sft-Navarasa-2.0",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "not stated on the model card",
        "serving_hardware": "local CPU",
    },
    "sarvam-2b-v0.5": {
        "id": "sarvam-2b-v0.5",
        "type": "existing_model",
        "provider": "imported",
        "model": "sarvamai/sarvam-2b-v0.5",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Sarvam AI Research License",
        "serving_hardware": "local CPU",
    },
    "bharat-tiny-v1-fused": {
        "id": "bharat-tiny-v1-fused",
        "type": "existing_model",
        "provider": "imported",
        "model": "eulogik/Bharat-Tiny-LLM-fused",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "smollm3-3b": {
        "id": "smollm3-3b",
        "type": "existing_model",
        "provider": "imported",
        "model": "HuggingFaceTB/SmolLM3-3B",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-4.0-micro": {
        "id": "granite-4.0-micro",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.0-micro",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-4.0-h-micro": {
        "id": "granite-4.0-h-micro",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.0-h-micro",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "granite-4.2-3b": {
        "id": "granite-4.2-3b",
        "type": "existing_model",
        "provider": "imported",
        "model": "ibm-granite/granite-4.2-3b",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "falcon3-3b": {
        "id": "falcon3-3b",
        "type": "existing_model",
        "provider": "imported",
        "model": "tiiuae/Falcon3-3B-Instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "TII Falcon-LLM License 2.0",
        "serving_hardware": "local CPU",
    },
    "phi-4-mini": {
        "id": "phi-4-mini",
        "type": "existing_model",
        "provider": "imported",
        "model": "microsoft/Phi-4-mini-instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "MIT",
        "serving_hardware": "local CPU",
    },
    "phi-3-mini": {
        "id": "phi-3-mini",
        "type": "existing_model",
        "provider": "imported",
        "model": "microsoft/Phi-3-mini-4k-instruct",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "MIT",
        "serving_hardware": "local CPU",
    },
    "gemma-4-e2b": {
        "id": "gemma-4-e2b",
        "type": "existing_model",
        "provider": "imported",
        "model": "google/gemma-4-E2B-it",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
    "ministral-3-3b": {
        "id": "ministral-3-3b",
        "type": "existing_model",
        "provider": "imported",
        "model": "mistralai/Ministral-3-3B-Instruct-2512",
        "hosting": "self_hosted",
        "utilisation": 0.5,
        "cost_basis": "table",
        "licence": "Apache-2.0",
        "serving_hardware": "local CPU",
    },
}


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=WORK, check=True)


def prepare() -> None:
    if WORK.exists():
        shutil.rmtree(WORK)
    run_root = ["pord", "init", str(WORK), "--name", "benchmark"]
    subprocess.run(run_root, cwd=ROOT, check=True)
    shutil.copy(EXAMPLE / "data" / "logs.jsonl", WORK / "logs.jsonl")
    shutil.copy(EXAMPLE / "data" / "labels.csv", WORK / "labels.csv")
    shutil.copy(EXAMPLE / "mapping.yaml", WORK / "mapping.yaml")
    shutil.copy(EXAMPLE / "eval.yaml", WORK / "eval.yaml")
    run(["pord", "import", "logs.jsonl", "--map", "mapping.yaml"])
    run(["pord", "task", "--id", "support-intent", "--tag", "route=support-intent"])
    run(
        [
            "pord",
            "provenance",
            "--task",
            "support-intent",
            "--rows",
            "synthetic",
            "--labels",
            "human",
            "--licence",
            "CC-BY-4.0",
            "--source",
            "Sachin-099/hinglish-support-intents-india",
        ]
    )
    run(["pord", "labels", "--task", "support-intent", "--from", "labels.csv"])
    shutil.copy(WORK / "eval.yaml", WORK / "tasks" / "support-intent" / "eval.yaml")
    run(["pord", "split", "--task", "support-intent", "--from-tag", "split"])


def complete_outputs() -> list[str]:
    ready = []
    for model_id in CONFIGS:
        path = BENCH / "outputs" / f"{model_id}.jsonl"
        if not path.exists():
            continue
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        if len(rows) == 300:
            ready.append(model_id)
    return ready


def import_runs(model_ids: list[str]) -> None:
    config_dir = WORK / "import-configs"
    config_dir.mkdir(exist_ok=True)
    for model_id in model_ids:
        config = CONFIGS[model_id]
        config_path = config_dir / f"{model_id}.yaml"
        config_path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
        source = BENCH / "outputs" / f"{model_id}.jsonl"
        run(
            [
                "pord",
                "import-run",
                "--task",
                "support-intent",
                "--from",
                str(source),
                "--config",
                str(config_path),
            ]
        )


def write_tables() -> None:
    sys.path.insert(0, str(ROOT / "src"))
    from pord.cli import _report_payload

    payload = _report_payload(WORK, "support-intent")
    decisions = {item["candidate_id"]: item for item in payload["recommendation"]["candidates"]}
    roster = yaml.safe_load((BENCH / "roster.yaml").read_text(encoding="utf-8"))
    roster_by_id = {item["id"]: item for item in roster["models"]}
    rows = []
    for run in payload["runs"]:
        candidate_id = run["candidate_id"]
        roster_id = "gemini-3.5-flash-lite" if candidate_id == "baseline" else candidate_id
        meta_path = BENCH / "runs" / f"{roster_id}.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        decision = decisions.get(candidate_id, {"passed": None, "reasons": ["baseline"]})
        languages = run.get("quality_by_language") or {}
        cost = run.get("cost_inr_per_thousand") or {}
        latency = run.get("latency_ms") or {}
        rows.append(
            {
                "id": roster_id,
                "n": run.get("n"),
                "quality": round(float(run["quality"]["mean"]), 4),
                "must_pass": round(float(run["must_pass_rate"]), 4),
                "en": round(float(languages.get("en", {}).get("mean", 0)), 4) if languages.get("en") else "",
                "hi": round(float(languages.get("hi", {}).get("mean", 0)), 4) if languages.get("hi") else "",
                "hinglish": round(float(languages.get("hinglish", {}).get("mean", 0)), 4) if languages.get("hinglish") else "",
                "en_n": languages.get("en", {}).get("n", ""),
                "hi_n": languages.get("hi", {}).get("n", ""),
                "hinglish_n": languages.get("hinglish", {}).get("n", ""),
                "cost_inr_per_1k": cost.get("primary", ""),
                "cost_basis": meta.get("cost_basis", cost.get("method", "")),
                "cost_u02": (cost.get("by_utilisation") or {}).get("0.2", ""),
                "cost_u05": (cost.get("by_utilisation") or {}).get("0.5", ""),
                "cost_u08": (cost.get("by_utilisation") or {}).get("0.8", ""),
                "latency_p50_ms": latency.get("p50", ""),
                "licence": (roster_by_id.get(roster_id) or {}).get("licence", ""),
                "where": meta.get("where", ""),
                "passed": "" if candidate_id == "baseline" else decision.get("passed"),
                "reasons": "baseline" if candidate_id == "baseline" else "; ".join(decision.get("reasons") or []),
            }
        )
    csv_path = BENCH / "results.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    write_results_md(rows, payload["recommendation"]["summary"])
    print(f"Wrote {csv_path}")
    print(payload["recommendation"]["summary"])


def write_results_md(rows: list[dict], summary: str) -> None:
    lines = [
        "# Benchmark results",
        "",
        "This draft scores complete 300-row runs on the public synthetic held-out set.",
        "It is not a decision about a real startup's traffic. It has not been published.",
        "",
        summary,
        "",
        "Pass rule: stay within 2 percentage points of the baseline overall, on must-pass,",
        "and on each language with at least 20 held-out examples, and cost less per 1,000",
        "requests than the baseline. A partial sample is not scored.",
        "",
        "Self-hosted decision cost uses the default GPU table at utilisation 0.5, unless a",
        "measured serving cost or a real GPU quote is recorded. Hosted models use paid list",
        "prices even when the run itself was free. Gemma 4 has no paid list price on the",
        "Gemini pricing page, so its cost cannot be compared.",
        "",
        "| id | n | quality | must-pass | en | hi | hinglish | cost INR/1k | cost basis | latency p50 ms | where | pass |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        passed = "baseline" if row["passed"] == "" else str(row["passed"])
        cost = row["cost_inr_per_1k"] if row["cost_inr_per_1k"] not in ("", None) else "not compared"
        latency = row["latency_p50_ms"] if row["latency_p50_ms"] not in ("", None) else "not measured"
        lines.append(
            "| {id} | {n} | {quality} | {must_pass} | {en} | {hi} | {hinglish} | {cost} | {cost_basis} | {latency} | {where} | {passed} |".format(
                id=row["id"],
                n=row["n"],
                quality=row["quality"],
                must_pass=row["must_pass"],
                en=row["en"],
                hi=row["hi"],
                hinglish=row["hinglish"],
                cost=cost,
                cost_basis=row["cost_basis"],
                latency=latency,
                where=row["where"],
                passed=passed,
            )
        )
    lines.extend(["", "## Pass or fail reasons", ""])
    for row in rows:
        lines.append(f"- {row['id']}: {row['reasons']}")
    lines.extend(
        [
            "",
            "## Self-hosted cost by utilisation",
            "",
            "These figures use the default GPU table in prices/default.yaml: INR 80 per hour.",
            "They are not a measured serving cost and not a live GPU quote.",
            "",
            "| id | utilisation 0.2 | utilisation 0.5 | utilisation 0.8 |",
            "| --- | --- | --- | --- |",
        ]
    )
    for row in rows:
        if row["cost_u05"] == "":
            continue
        lines.append(f"| {row['id']} | {row['cost_u02']} | {row['cost_u05']} | {row['cost_u08']} |")
    lines.extend(
        [
            "",
            "Language sample sizes on this held-out set: English 142, Hindi 60, Hinglish 98.",
            "The machine-readable table is benchmark/results.csv.",
            "",
        ]
    )
    path = BENCH / "results.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {path}")


def main() -> int:
    if not (EXAMPLE / "data" / "logs.jsonl").exists():
        print("Missing public practice data. Run python3 examples/hinglish-support/fetch.py")
        return 1
    ready = complete_outputs()
    if "gemini-3.5-flash-lite" not in ready:
        print("Baseline outputs are missing or incomplete. A partial sample is not scored.")
        return 1
    prepare()
    import_runs(ready)
    run(["pord", "report", "--task", "support-intent", "--no-examples"])
    write_tables()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
