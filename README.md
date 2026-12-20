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

A second practice set uses the public synthetic dataset `Sachin-099/hinglish-support-intents-india`. It is labelled support text, and it is not a real startup export. Download it, then score a live model when `GEMINI_API_KEY` is in `.pord-secrets`:

```bash
python3 examples/hinglish-support/fetch.py
```

See `examples/hinglish-support/ATTRIBUTION.md`.

```bash
pord demo --path /tmp/pord-demo
```

The report is written to `/tmp/pord-demo/tasks/ticket-classification/reports/report.md`.

## Run it on your own logs

```bash
pord init ./my-task --name support
cd ./my-task
pord import logs.jsonl --map mapping.yaml
pord task --id ticket-classification --tag route=classify-ticket
pord profile --task ticket-classification
pord labels --task ticket-classification --from labels.csv
pord split --task ticket-classification --seed 7
pord baseline --task ticket-classification
pord candidates --task ticket-classification --config candidates.yaml
```

If the export has labels but no model outputs, score the current model live:

```bash
pord baseline --task ticket-classification --config frontier.yaml
pord report --task ticket-classification
pord suggest-tasks
pord suggest-evals --task ticket-classification
```

`mapping.yaml` maps your log fields onto the trace schema. `labels.csv` needs `trace_id` and `value`. `candidates.yaml` lists the cheaper options. A candidate can be a local rule set, or an OpenAI-compatible endpoint:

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
- Cost per 1,000 requests in rupees
- Latency on the machine that ran the evaluation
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
```

The review screen listens on `127.0.0.1:8765`. The proxy listens on `127.0.0.1:8787` and needs `tasks/<task>/routes.yaml` with a `baseline` route and a `candidate` route. Each stage change is stored with the approver's name.

## Tests

```bash
python3 -m pytest
```
