"""Offline example: synthetic support-ticket classification."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from pord.cli import (
    baseline,
    bundle_export,
    bundle_smoke,
    candidates_run,
    import_cmd,
    labels,
    profile,
    report,
    split,
    task,
)
from pord.project import init_project
from pord.store import write_yaml

LABELS = ["billing", "refund", "delivery", "other"]

TEXTS = {
    "en": {
        "billing": "I was charged twice for my subscription invoice.",
        "refund": "Please refund the payment for the cancelled plan.",
        "delivery": "My package is late and the tracking has not moved.",
        "other": "How do I change the email on my account?",
    },
    "hi": {
        "billing": "मेरे बिल में दो बार शुल्क लग गया है।",
        "refund": "कृपया रद्द किए गए प्लान का पैसा वापस करें।",
        "delivery": "मेरा ऑर्डर अभी तक डिलीवर नहीं हुआ है।",
        "other": "मैं अपने खाते का ईमेल कैसे बदलूँ?",
    },
    "hinglish": {
        "billing": "Mere invoice pe double charge ho gaya hai.",
        "refund": "Mera refund abhi tak nahi aaya, please check karo.",
        "delivery": "Mera order late hai aur delivery update nahi aa raha.",
        "other": "Account ka email change karna hai, kaise karun?",
    },
}


def build_example_files(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    labels = []
    index = 0
    for language, by_label in TEXTS.items():
        for n in range(30):
            for label, text in by_label.items():
                index += 1
                trace_id = f"t{index:04d}"
                conversation = f"c{index:04d}"
                suffix = {"en": " Thanks.", "hi": " धन्यवाद।", "hinglish": " please."}[language]
                noisy = text if n % 7 else text + suffix
                baseline = label if not _baseline_miss(language, n) else "other"
                rows.append(
                    {
                        "ticket_id": trace_id,
                        "created_at": f"2026-11-{(n % 27) + 1:02d}T10:00:00Z",
                        "model": "gpt-4.1-mini",
                        "provider": "openai",
                        "messages": [
                            {"role": "system", "content": "Classify the support ticket."},
                            {"role": "user", "content": noisy},
                        ],
                        "completion": baseline,
                        "prompt_tokens": 40,
                        "completion_tokens": 2,
                        "latency_ms": 420,
                        "conversation_id": conversation,
                        "route": "classify-ticket",
                    }
                )
                labels.append({"trace_id": trace_id, "value": label, "labeller": "example"})
    with (folder / "logs.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (folder / "labels.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["trace_id", "value", "labeller"])
        writer.writeheader()
        writer.writerows(labels)
    write_yaml(
        folder / "mapping.yaml",
        {
            "fields": {
                "id": "ticket_id",
                "timestamp": "created_at",
                "input_messages": "messages",
                "output": "completion",
                "input_tokens": "prompt_tokens",
                "output_tokens": "completion_tokens",
            },
            "defaults": {"output_source": "frontier_output", "currency": "USD"},
            "tags": {"route": "route"},
        },
    )
    write_yaml(
        folder / "eval.yaml",
        {
            "version": "ticket-classification-v1",
            "tolerance": 0.02,
            "min_language_n": 20,
            "criteria": [
                {"id": "allowed", "type": "allowed_values", "values": LABELS, "must_pass": True, "weight": 1},
                {"id": "label", "type": "label_match", "must_pass": True, "weight": 3},
            ],
        },
    )
    write_yaml(
        folder / "candidates.yaml",
        {
            "candidates": [
                {
                    "id": "prompt-variant",
                    "type": "prompt_variant",
                    "provider": "local_rules",
                    "model": "local-rules",
                    "licence": "example rules, not a model",
                    "default_label": "other",
                    "rules": _strong_rules(),
                },
                {
                    "id": "small-open-sim",
                    "type": "existing_model",
                    "provider": "local_rules",
                    "model": "local-rules",
                    "licence": "example rules standing in for a small open model",
                    "default_label": "other",
                    "rules": _english_rules(),
                },
                {
                    "id": "indic-open-sim",
                    "type": "existing_model",
                    "provider": "local_rules",
                    "model": "local-rules",
                    "licence": "example rules standing in for an Indian open model",
                    "default_label": "other",
                    "rules": _strong_rules(),
                },
            ]
        },
    )


def run_demo(path: Path) -> Path:
    example = Path(__file__).resolve().parents[2] / "examples" / "ticket-classification"
    if not (example / "logs.jsonl").exists():
        build_example_files(example)
    if path.exists():
        raise FileExistsError(f"{path} already exists. Choose a new --path.")
    init_project(path, "ticket-classification-demo")
    # Copy task files the demo commands expect beside the project.
    for name in ("logs.jsonl", "labels.csv", "mapping.yaml", "eval.yaml", "candidates.yaml"):
        (path / name).write_text((example / name).read_text(encoding="utf-8"), encoding="utf-8")
    import_cmd(path / "logs.jsonl", mapping=path / "mapping.yaml", project=path)
    task(task_id="ticket-classification", tag="route=classify-ticket", prompt_prefix=None, project=path)
    profile(task="ticket-classification", project=path)
    labels(task_id="ticket-classification", source=path / "labels.csv", project=path)
    (path / "tasks" / "ticket-classification" / "eval.yaml").write_text((path / "eval.yaml").read_text(encoding="utf-8"), encoding="utf-8")
    split(task_id="ticket-classification", seed=7, from_tag=None, time_ordered=False, project=path)
    baseline(
        task_id="ticket-classification",
        config=None,
        baseline_tuned=None,
        tuning_note="",
        tuning_ids=None,
        project=path,
    )
    candidates_run(task_id="ticket-classification", config=path / "candidates.yaml", project=path)
    report(task_id="ticket-classification", include_examples=True, project=path)
    recommendation = json.loads((path / "tasks" / "ticket-classification" / "reports" / "recommendation.json").read_text())
    if recommendation.get("candidate_id"):
        bundle_export(task_id="ticket-classification", candidate_id=recommendation["candidate_id"], project=path)
        bundle_smoke(bundle=path / "bundles" / f"ticket-classification-{recommendation['candidate_id']}", task_id="ticket-classification", project=path)
    return path / "tasks" / "ticket-classification" / "reports" / "report.md"


def _baseline_miss(language: str, n: int) -> bool:
    if language == "en":
        return n % 11 == 0
    if language == "hi":
        return n % 6 == 0
    return n % 4 == 0


def _strong_rules() -> dict:
    return {
        "billing": ["charged", "invoice", "bill", "शुल्क", "बिल", "charge"],
        "refund": ["refund", "वापस", "paisa"],
        "delivery": ["package", "tracking", "delivery", "डिलीवर", "ऑर्डर", "order", "late"],
    }


def _english_rules() -> dict:
    return {
        "billing": ["charged", "invoice", "subscription"],
        "refund": ["refund", "payment"],
        "delivery": ["package", "tracking"],
    }
