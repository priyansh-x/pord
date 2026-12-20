# How version 0 is put together

Pord is a local command-line tool. A project is a folder. The important files are readable: JSONL for traces and results, YAML for config, Markdown for the report.

## The loop

1. `pord import` maps a JSONL or CSV log onto the trace schema and stores the original row.
2. `pord profile` counts traces, languages, models, and cost in rupees.
3. `pord task` keeps the traces that belong to one task.
4. Human labels and `eval.yaml` define a good answer.
5. `pord split` groups related traces, then assigns groups to train, validation, and held-out with a fixed seed. `--time-ordered` holds out the later groups.
6. `pord baseline` scores the outputs already stored in the log.
7. `pord candidates` runs cheaper options on the same held-out traces and caches each output. `pord import-run` scores outputs produced on another machine, such as a Colab GPU.
8. `pord report` compares quality, uncertainty, cost, latency, paired differences, and classification precision and recall, and may say do not switch. `pord provenance` records the source of the rows and labels. `pord serving-cost` records the GPU quote used for self-hosted cost.
9. `pord bundle export` writes the approved candidate, checksums, provenance, and a rollout note.
10. `pord train` checks provenance first. LoRA runs only when the optional training packages are installed.
11. `pord review` serves a local label screen. `pord redact` writes a redacted copy for sharing.
12. `pord rollout` records who approved a stage. `pord proxy` sends local traffic through shadow, a traffic share, fallback, or rollback.
13. `pord suggest-tasks` and `pord suggest-evals` propose groupings and checks for a person to confirm.
14. `pord shadow-compare` scores the proxy log against the eval suite.
15. `pord judge-check` compares judge verdicts with human labels. `pord language-check` compares heuristic language labels with a human sample. `pord monitor` re-scores new traces and flags a quality or cost change.

## Invariants

- Held-out traces are not used to train or to choose a checkpoint.
- Traces in the same conversation, session, or user, with the same normalised input, or with near-duplicate input, stay in one split.
- When a validation split exists, LoRA keeps the checkpoint with the lowest validation loss. The held-out split is not used for that choice.
- A language with too few held-out examples cannot be marked as passed.
- Network calls happen only for an `openai_compatible` candidate, and offline mode refuses them.
- Training on frontier-model outputs stops unless the policy allows it and the operator confirms.

## What version 0 does not do

It does not upload logs or host models. The local proxy can shadow or split traffic only after a person records approval.
