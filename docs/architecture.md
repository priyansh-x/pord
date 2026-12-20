# How version 0 is put together

Pord is a local command-line tool. A project is a folder. The important files are readable: JSONL for traces and results, YAML for config, Markdown for the report.

## The loop

1. `pord import` maps a JSONL or CSV log onto the trace schema and stores the original row.
2. `pord profile` counts traces, languages, models, and cost in rupees.
3. `pord task` keeps the traces that belong to one task.
4. Human labels and `eval.yaml` define a good answer.
5. `pord split` groups related traces, then assigns groups to train, validation, and held-out with a fixed seed.
6. `pord baseline` scores the outputs already stored in the log.
7. `pord candidates` runs cheaper options on the same held-out traces and caches each output.
8. `pord report` compares quality, uncertainty, cost, and latency, and may say do not switch.
9. `pord bundle export` writes the approved candidate, checksums, provenance, and a rollout note.
10. `pord train` checks provenance first. LoRA runs only when the optional training packages are installed.

## Invariants

- Held-out traces are not used to train or to choose a checkpoint.
- Traces in the same conversation, or with the same normalised input, stay in one split.
- A language with too few held-out examples cannot be marked as passed.
- Network calls happen only for an `openai_compatible` candidate, and offline mode refuses them.
- Training on frontier-model outputs stops unless the policy allows it and the operator confirms.

## What version 0 does not do

It does not upload logs, host models, or move live traffic. The report includes a written rollout plan: shadow, staged traffic, fallback, and rollback.
