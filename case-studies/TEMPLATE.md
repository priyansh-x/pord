# Pord case study template

Copy this file to `case-studies/<task>.md` and fill in every section. Keep the order. A reader should get the verdict from the first two lines and the evidence from the table.

## Writing rules

- Start with the verdict. "Do not switch" is a complete, publishable result. Never reframe it as a win.
- Label every claim: **[Fact]** for something in a saved file or a cited source, **[Vendor claim]** for a provider's own statement, **[Opinion]** for a judgement.
- Every number cites the saved file it comes from, by repository path. If no file holds the number, leave the cell blank and say why. Never estimate.
- A public practice set is not a decision about a real startup's traffic. Say so near the top.
- Say where each run happened: locally, on a Google Colab GPU (name the GPU), or hosted by a provider.
- No em dashes. Short sentences. Plain words.

## Structure note

Interlock publishes two case studies (https://getinterlock.ai/case-studies/structured-extraction.html and https://getinterlock.ai/case-studies/prior-authorization.html, read 21 December 2026). Both use the same order: a one-line headline result, a TL;DR with three numbers, a chart of the top systems, "Where this work shows up" with the teams that do it, a real example (structured extraction only), "What Interlock built", a four-part methodology, and a full table of every system with quality, cost and speed. This template keeps that order and readability. It adds what Pord's pass rule needs: per-language results, intervals, must-pass rate, the cost basis, where each model ran, and a verdict that can be "do not switch".

---

# <Task name>: <switch | do not switch>

## 1. Verdict

**<Switch to CANDIDATE | Do not switch.>** One or two sentences on why, naming the check that decided it (for example "every candidate that matched quality cost more per 1,000 requests").

> Source: `<path>/recommendation.json`, `<path>/report.md`.
> Scope: <public practice set | startup export>. A practice-set result is not a decision about a real startup's traffic.

## 2. The task, and who runs it

- What the model does, in one sentence.
- Allowed outputs (labels or format).
- Which teams run this kind of task (support, ops, risk, growth). Mark as **[Opinion]** unless a source says so.

## 3. One real example

One held-out row, quoted exactly from the dataset, with its gold label, the baseline's output, and the best candidate's output. Name the row id and the files the outputs come from.

| Field | Value | Source |
| --- | --- | --- |
| Row id | | |
| Text | | dataset |
| Gold label | | labels |
| Baseline output | | |
| Best candidate output | | |

## 4. Dataset

| Item | Value |
| --- | --- |
| Name and link | |
| Licence | |
| Rows | synthetic or real |
| Labels | human, model, or synthetic; human sample checked and agreement |
| Split | published or pord seeded |
| Held-out size | |
| Held-out per language | English n, Hindi n, Hinglish n (each must be at least 20) |
| Language labels | method (heuristic-v0, dataset tags) |

## 5. Where each model ran

| System | Where it ran | Hardware | Notes |
| --- | --- | --- | --- |
| baseline | hosted by <provider> | | free tier or paid |
| candidate | locally / Colab <GPU> / hosted | | |

## 6. Method

- Prompt: quote the system prompt, or link the config file.
- Settings: temperature or greedy decoding, max tokens, batch size, thinking on or off.
- Scoring: the eval suite id and criteria (for example allowed-values check and label match, with weights).
- Training, if any: base model, method (LoRA, QLoRA), rank, data used, where it trained. Say which details were not recorded.
- Baseline tuning: say plainly whether the baseline prompt was tuned. An untuned baseline makes candidates look better than they would against a tuned one.
- Pass rule, stated exactly:
  1. Overall quality within 2 percentage points of the baseline.
  2. Must-pass rate within 2 percentage points of the baseline.
  3. English, Hindi and Hinglish each within 2 percentage points, for each language with at least 20 held-out examples. Any language worse beyond tolerance is a fail.
  4. Lower cost per 1,000 requests than the baseline.
  5. If `eval.yaml` sets `max_latency_p95_ms`, p95 latency within it.
  6. A partial sample caused by a quota is not a pass.
  7. A commercial switch also needs a licence that allows commercial use.

## 7. Full results

Every candidate, including the ones that failed badly. Quality is the weighted eval score. Latency only where it was recorded; otherwise leave it blank.

| System | Ran on | Quality | 95% interval | Must-pass | English | Hindi | Hinglish | INR / 1k requests | Latency p50 (ms) | Passed | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | | | | | | | | | | n/a | |

Source: `<path>/report.md`.

## 8. Cost basis

Say which basis each cost uses:

- **Price table:** list prices in `prices/default.yaml` (date, USD/INR rate). Quote the inputs.
- **Serving quote:** recorded with `pord serving-cost`.
- **Measured:** latency measured on the serving hardware with `cost_basis: measured`.

Show the arithmetic for at least the baseline and one candidate. Note any utilisation range shown in the report.

## 9. Limits

List everything that weakens the result: synthetic rows, small language samples, untuned baseline, free-tier stand-in for the real frontier model, missing latency, default price table, heuristic language labels, training details not recorded, held-out set reused for cascade proposals.

## Sources

Every repository file and external link used, with dates.
