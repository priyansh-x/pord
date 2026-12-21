# Pilot path

This is the path for one validation pilot. One startup, one repeated task, one report. The logs stay on the startup's machine.

A pilot answers four questions:

1. Does this startup have a repeated task with enough held-out examples to compare models?
2. Can pord score the current model and at least one cheaper option on the same examples?
3. Does the report give a decision the engineer can explain: switch, or do not switch?
4. If a candidate passes, can the startup export a bundle and smoke-test it locally?

A do-not-switch result is a completed pilot. The pilot fails only when the data, the labels, or the run cannot support a decision.

## What the startup brings

- A JSONL or CSV export of one task. Each row needs an input. If the current model already answered, include that output. Rows with an input and no output are imported and marked as having no recorded output.
- The name of the current model, and a price the startup actually pays, or permission to use the editable price table as a starting estimate.
- A definition of a good answer. For classification, that is the allowed labels and a human label on the held-out examples.
- The intended use: commercial or research. A commercial pilot blocks a candidate whose licence does not allow that use.
- Where each candidate is allowed to run. A local model keeps the text on the machine. A hosted candidate sends the task input to that provider.

If the export has no human labels, the pilot includes a labelling pass. A person labels the held-out examples, or a sample large enough to score. Model-written labels cannot support a switch until a human sample of at least 20 agrees at least 90 percent.

## What stays local

Pord writes only inside the project folder. It sends task text over the network only when the baseline or a candidate is configured to call an endpoint. `pord offline on` refuses those calls. API keys stay in `.pord-secrets` or the environment, and that file stays out of git.

Show this on the call by running the import and the report with the network off, when the baseline outputs are already in the export.

## Before the call

Install pord on the machine that holds the export:

```bash
python3 -m pip install -e .
```

Agree the task in one sentence, for example: "Classify a support message into one intent." Agree the languages that matter. Agree that the held-out examples will not be used to train or to pick the winner early.

Copy the price table into the project and edit it before anyone treats a rupee figure as a decision:

```bash
pord init ./pilot --name pilot
cd ./pilot
```

`pord init` writes `prices.yaml` from the default table. Those defaults are not a live quote.

## The run

Map the export fields, then import. A wrong map imports zero rows and the command exits with an error. Fix the map before continuing. If a later import changes rows already assigned to a task, pord warns that `pord task` must be run again.

```bash
pord import logs.jsonl --map mapping.yaml
pord task --id support-intent --tag route=classify
pord profile --task support-intent
```

`mapping.yaml` names the columns. A minimal map looks like this:

```yaml
fields:
  id: id
  input: text
  output: answer
  model: model
defaults:
  output_source: frontier_output
  currency: USD
tags:
  route: route
```

Map `model` to the column that names the current model. If that name is missing, the traces store `unknown`.

Record where the rows and labels came from:

```bash
pord provenance --task support-intent --rows real --labels human --licence "startup export" --source "pilot logs"
```

Import labels, put the eval checks in the task folder, and split:

```bash
pord labels --task support-intent --from labels.csv
cp eval.yaml tasks/support-intent/eval.yaml
pord split --task support-intent --seed 7
```

`labels.csv` needs `trace_id` and `value`. Every held-out example needs a human label before scoring. If the labels change after a run, score the baseline and the candidates again before writing the report.

If the export already marks a published split, use `pord split --task support-intent --from-tag split`. Keep conversations and near-duplicate inputs in one split. The split command checks that.

`eval.yaml` names the allowed labels and the checks. A minimal classification suite looks like this:

```yaml
version: support-intent-v1
tolerance: 0.02
min_language_n: 20
criteria:
- id: allowed
  type: allowed_values
  values: [billing, refund, delivery, other]
  must_pass: true
  weight: 1
- id: label
  type: label_match
  must_pass: true
  weight: 3
```

Score the current model. If the export already contains its outputs:

```bash
pord baseline --task support-intent
```

`pord baseline` without `--config` refuses when held-out rows have no recorded output.

If the export has inputs and labels but no outputs, score the current model through its endpoint:

```bash
pord baseline --task support-intent --config frontier.yaml
```

Tune the baseline prompt before treating a switch verdict as stable. An untuned prompt can flip the verdict: the same candidate can pass against a weak prompt and fail against a stronger one. Use only train or validation rows for that tuning. Never use held-out rows.

Record whether the prompt was tuned:

```bash
pord baseline --task support-intent --baseline-tuned true --tuning-note "10 retrieved examples from the train split" --tuning-ids tuning-ids.txt
```

`--baseline-tuned false` records an untuned prompt. If the flag is omitted, the report says the tuning was not recorded. `tuning-ids.txt` lists one trace id per line. Pord refuses ids from the held-out split. The same fields can sit in `frontier.yaml` as `baseline_tuned` and `baseline_tuning_note`.

The report prints `Baseline prompt tuned: yes / no / not recorded` near the top. If it is no or not recorded, the report warns that a switch verdict against an untuned baseline may not hold. That warning does not change the pass rule.

Score the cheaper candidates on the same held-out examples:

```bash
pord candidates --task support-intent --config candidates.yaml
```

`examples/open-model-candidates/candidates.yaml` is a documented example with one local Hugging Face open model and one OpenAI-compatible endpoint candidate. Each entry records the licence and where that candidate runs. That file is not a scored result. This pilot path does not download those models.

A local `local_hf` candidate runs on the machine that executes pord. An `openai_compatible` candidate sends the task input to the configured `base_url`. Record whether that URL is a local server, a Colab or Kaggle GPU, or a hosted provider.

Start with the cheapest options: a prompt or format change, then an existing small model. Train only if those miss and the training rows are allowed. A GPU run done on another machine can be brought back with `pord import-run`.

A self-hosted decision cost uses the default GPU table unless the run sets `cost_basis: measured` and the latency was measured on the serving hardware, or a serving quote is recorded with `pord serving-cost`.

A candidate can also record measured throughput:

```yaml
measured_throughput:
  requests_per_second: 4
  batch_size: 1
  hardware: "startup L4"
  hourly_inr: 80
  price_source: "startup GPU invoice"
  serving_setup: startup
```

The report shows that throughput and the cost it implies next to the default-table cost. The implied cost replaces the decision cost only when `serving_setup` is `startup` and the hardware is the startup's own serving setup. A throughput figure from a Colab or Kaggle notebook's batched pass is not serving hardware and stays a note. If any of requests per second, batch size, hardware, GPU hourly price, or price source is missing, pord keeps the existing cost basis and names the missing value. It does not fill the gap.

If the startup has a real GPU quote, record it before the report:

```bash
pord serving-cost --task support-intent --hourly-inr 80 --requests-per-second 4 --utilisation 0.5
```

Write the report:

```bash
pord report --task support-intent
```

The report is `tasks/support-intent/reports/report.md`.

## How to read the result with the startup

Read the first line first. If the rows are synthetic, that line says this is a practice set, not a decision about a startup's traffic. Otherwise it says switch, or do not switch.

Then check, in this order:

1. Held-out size, and whether each language that matters has at least 20 examples.
2. Quality and must-pass rate against the current model, including the uncertainty interval.
3. Cost per 1,000 requests in rupees, and whether that cost came from the price table, a serving quote, measured latency, or measured throughput on the startup's own serving setup. If the baseline model is unknown or missing from the price table, the report says so plainly.
4. Latency p50 and p95, and the hardware named on the run. If only some rows have `latency_ms`, the report says how many rows those percentiles come from. Missing latency is not estimated.
5. Which labels the candidate still loses.
6. Licence and provenance. A restricted licence or unchecked model labels block a switch.
7. The recommendation reasons. A quality win with a higher cost is a do-not-switch.

Ask the engineer whether the failures are acceptable for this task. The report does not replace that judgement.

## If the report says do not switch

Stop. Keep the current model. Write down why: quality, a language, cost, licence, or labels. That record is the pilot result.

A cascade proposal in the report is a hypothesis. Weak labels chosen on the same held-out set have to be rechecked on new examples before anyone uses the cascade.

## If the report says switch

Export only the candidate named in the recommendation, then smoke-test the bundle:

```bash
pord bundle export --task support-intent --candidate <candidate-id>
pord bundle smoke --task support-intent --bundle bundles/support-intent-<candidate-id>
```

The bundle holds the candidate config, prompt, eval suite, held-out summary, provenance summary, licence notes, and the report. It does not include customer examples.

A pass is permission to plan a rollout. It is not permission to move live traffic. The rollout stays staged: shadow, then a small share, then more, with the current model kept as fallback. A person records each approval. The pilot can stop at the bundle and the smoke test.

## What to record after the pilot

- The task, the current model, and the held-out size.
- Whether the startup could produce labels.
- The recommendation and the reason.
- Whether cost, data location, or both were the reason they cared.
- Whether they would run a second task.

These notes are for the validation decision. They stay with the startup unless the startup chooses to share the report.

## What this pilot does not do

- It does not upload the export.
- It does not change production traffic.
- It does not treat a public practice set as the startup's result.
- It does not claim a self-hosted model is cheaper until the cost line uses the startup's own quote or a measured serving cost.
- It does not cover voice.

## Practice sets

The repository includes public practice sets for learning the commands. `examples/hinglish-support` is synthetic. `examples/sentimix-hinglish` is a real public tweet set. Neither one is a pilot. The SentiMix baseline is a separate run, after the free daily quota resets. A pilot uses the startup's own export.
