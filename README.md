# pord

Pord is a local-first command-line tool. It takes exported AI logs for one repeated task and checks, on held-out examples, whether a cheaper option is good enough to replace the current model.

Version 0 runs on your machine. It does not require an account and it does not upload logs.

## Install

```bash
python3 -m pip install -e .
```

LoRA training is optional and needs extra packages plus enough memory:

```bash
python3 -m pip install -e ".[train]"
```

## Run the example

The example uses synthetic support-ticket logs in English, Hindi, and Hinglish. The cheaper candidates in that example are local rule classifiers, so the loop can run without a GPU or an API key.

A small synthetic extraction example is in `examples/extraction-address`. It scores each JSON output against that row's own expected record. It is not a pilot.

A second practice set uses the public synthetic dataset `Sachin-099/hinglish-support-intents-india`. It is labelled support text, and it is not a real startup export. Download it, then score a live model when `GEMINI_API_KEY` is in `.pord-secrets`:

```bash
python3 examples/hinglish-support/fetch.py
```

See `examples/hinglish-support/ATTRIBUTION.md`.

The unpublished public benchmark draft for that set is in `benchmark/`. It scores complete 300-row held-out runs only. A public practice set is not a decision about a real startup's traffic. See `benchmark/README.md` and the combined report in `benchmark/benchmark-report.md`.

A second public set uses the real Hinglish tweets from SemEval-2020 Task 9. The published test split is the held-out set. Download it before importing:

```bash
python3 examples/sentimix-hinglish/fetch.py
```

See `examples/sentimix-hinglish/ATTRIBUTION.md`.

```bash
pord demo --path /tmp/pord-demo
```

The report is written to `/tmp/pord-demo/tasks/ticket-classification/reports/report.md`.

## Pilot path

For one startup pilot, follow `docs/pilot.md`. The logs stay on the startup's machine. A report that says do not switch is a completed pilot.

## Run it on your own logs

```bash
pord init ./my-task --name support
cd ./my-task
pord import logs.jsonl --map mapping.yaml
pord task --id ticket-classification --tag route=classify-ticket
pord profile --task ticket-classification
pord labels --task ticket-classification --from labels.csv
pord split --task ticket-classification --seed 7
pord split --task ticket-classification --seed 7 --time-ordered
pord baseline --task ticket-classification
pord candidates --task ticket-classification --config candidates.yaml
```

If the export has labels but no model outputs, score the current model live:

```bash
pord baseline --task ticket-classification --config frontier.yaml
pord baseline --task ticket-classification --baseline-tuned true --tuning-note "few-shot examples from the train split"
pord report --task ticket-classification
pord suggest-tasks
pord suggest-evals --task ticket-classification
```

`mapping.yaml` maps your log fields onto the trace schema. `labels.csv` needs `trace_id` and `value`. `candidates.yaml` lists the cheaper options. A candidate can be a local rule set, a local Hugging Face model, or an OpenAI-compatible endpoint. `examples/open-model-candidates/candidates.yaml` shows one local open model and one endpoint candidate, with licence and where each runs. That example is not a scored run.

```yaml
candidates:
  - id: small-open
    type: existing_model
    provider: openai_compatible
    base_url: http://127.0.0.1:8000/v1
    model: Qwen/Qwen3-4B
    api_key_env: PORD_API_KEY
    price_model: local-rules
    hosting: self_hosted
```

Edit `prices.yaml` before using a cost number in a real decision. The shipped prices are defaults, not live quotes.

## Training

```bash
pord train --task ticket-classification --base Qwen/Qwen3-4B --prepare-only
```

If the training split contains frontier-model outputs, pord warns and stops. Continue only with `--confirm-frontier-training`, and only after you have checked the provider terms. Pord does not provide legal advice.

A short CPU smoke train on `HuggingFaceTB/SmolLM2-135M-Instruct` completed two steps and saved an adapter. That checks the training path. It is not a quality result. A real task needs a chosen base model, more steps, and a GPU the startup controls.

## What a report contains

- Quality overall and by language, with sample sizes and a bootstrap interval
- The paired quality difference against the baseline
- Classification precision, recall, and confusion mistakes by language, when labels exist
- Must-pass rate
- Cost per 1,000 requests in rupees, including the blended cost of a cascade that falls back
- For a self-hosted candidate, the cost implied by sequential latency, and the GPU hourly price that would match the baseline
- Latency p50 and p95 on the machine that ran the evaluation, including how many rows those percentiles use when some rows have no timing
- Where the candidate wins or loses against the baseline, by label
- A cascade proposal when the candidate is weak on some predicted labels
- A licence check for the project's intended use
- Whether the baseline prompt was tuned, and a warning when that was not recorded
- A recommendation, including "do not switch"
- A written rollout plan: shadow, staged traffic, fallback, and rollback

## Review, redaction, and rollout

```bash
pord review --task ticket-classification
pord redact --task ticket-classification
pord offline on
pord rollout --task ticket-classification --stage shadow --by "your name"
pord proxy --task ticket-classification
pord rollback --task ticket-classification --by "your name"
pord judge-check --task ticket-classification
pord monitor --task ticket-classification --from new-logs.jsonl --map mapping.yaml
pord language-check --task ticket-classification --from language-labels.csv
pord import-run --task ticket-classification --from gpu-outputs.jsonl --config gpu-candidate.yaml
pord provenance --task ticket-classification --rows synthetic --labels human --licence CC-BY-4.0 --source "public practice set"
pord serving-cost --task ticket-classification --hourly-inr 25 --requests-per-second 4 --utilisation 0.5
```

`pord provenance` records whether rows and labels are real, synthetic, or model-written. If labels came from a model, a switch waits until `--human-checked` is at least 20 and `--human-agreed` is at least 90 percent of that sample. `pord serving-cost` records the GPU quote. The next report uses that quote for self-hosted cost and still shows the price-table cost. A candidate can record `measured_throughput`. That cost replaces the decision cost only when the hardware and price are recorded as the startup's own serving setup.

`gpu-outputs.jsonl` needs one row per held-out trace: `trace_id`, `output`, and `latency_ms`. `input_tokens` and `output_tokens` are optional. The candidate config needs `id`, `hosting: self_hosted`, and `serving_hardware`. Set `cost_basis: measured` only when that latency was measured on the machine that would serve the model. A CPU timing stays a note; the decision cost keeps using the price table.

`language-labels.csv` needs `trace_id` and `language`.

`judge-check` needs judge criteria in `eval.yaml`. `monitor` scores the new file and compares it with the saved run. It does not change the live route. Set `max_latency_p95_ms` in `eval.yaml` when the task has a latency limit.

The review screen listens on `127.0.0.1:8765`. The proxy listens on `127.0.0.1:8787` and needs `tasks/<task>/routes.yaml` with a `baseline` route and a `candidate` route. Each stage change is stored with the approver's name.

## Tests

```bash
python3 -m pytest
```
