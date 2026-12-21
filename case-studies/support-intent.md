# Support intent classification in English, Hindi and Hinglish: do not switch

**Scope:** a public, synthetic practice set. This is not a decision about any real startup's traffic. A startup's own export, prices and serving quote could give a different answer.

## 1. Verdict

**Do not switch.** No cheaper candidate passed Pord's held-out comparison. **[Fact]** (`examples/hinglish-support/results/recommendation.json`: `"decision": "do_not_switch"`).

The best candidate, Qwen3-8B with a QLoRA adapter run on a Google Colab Tesla T4, matched or beat the baseline on every quality check. It failed on one check only: cost. It costs INR 35.5556 per 1,000 requests on Pord's default self-hosted price table, against INR 3.4215 for the hosted gemini-3.5-flash-lite baseline. **[Fact]** (`examples/hinglish-support/results/report.md`, "Candidates" and "Why"; `recommendation.json`, reason "cost per 1,000 requests is not lower than the baseline").

Under Pord's rule, a quality win that costs more is a do-not-switch. That is the result.

A second gate would also block a switch: the held-out labels were written by a model, not checked by people (see section 9).

## 2. The task, and who runs it

- Classify one customer support message into exactly one of ten intents: `payment_failed`, `refund_status`, `order_delay`, `wrong_or_damaged_item`, `cancel_order`, `login_issue`, `kyc_verification`, `network_or_recharge_issue`, `billing_dispute`, `feedback_or_other`. **[Fact]** (`examples/hinglish-support/eval.yaml`)
- Messages are in English, Hindi in Devanagari, and Hinglish in Latin script. **[Fact]** (`docs/benchmark.md`)
- **[Opinion]** Support and operations teams at consumer apps in India (payments, e-commerce, telecom recharge, lending with KYC) run this kind of routing step before a ticket reaches an agent or an automated reply. The intent names point to that setting. No customer of Pord runs this task today.

## 3. One example from the dataset

Text and gold label read from the dataset's public test split through the Hugging Face datasets server on 21 December 2026. Per-row baseline outputs are not saved in the repo, so only the GPU candidates' outputs are shown.

| Field | Value | Source |
| --- | --- | --- |
| Row id | r01243 (held-out, Hinglish) | dataset test split |
| Text | "Duplicate checkout ho gaya, extra order dispatch se pehle rok do." | dataset test split |
| Gold label | `cancel_order` | dataset test split |
| Baseline output | not saved per row | |
| Qwen3-4B | `order_delay` (wrong) | `results/gpu/qwen3-4b.jsonl` |
| Qwen3-8B 4-bit | `order_delay` (wrong) | `results/gpu/qwen3-8b-4bit.jsonl` |
| Qwen3-8B QLoRA | `cancel_order` (right) | `results/gpu/qwen3-8b-lora.jsonl` |

The row was picked because the trained model disagrees with both untrained ones. It shows one case. It does not show the overall result.

## 4. Dataset

| Item | Value | Source |
| --- | --- | --- |
| Name | [Sachin-099/hinglish-support-intents-india](https://huggingface.co/datasets/Sachin-099/hinglish-support-intents-india) | `examples/hinglish-support/ATTRIBUTION.md` |
| Licence | CC BY 4.0 | `results/provenance.yaml` |
| Rows | Synthetic. The dataset card says every row is synthetic. | `ATTRIBUTION.md`, `provenance.yaml` |
| Labels | Recorded as `human` in `provenance.yaml`, with `human_checked: 0` and `human_agreed: 0`. The dataset itself says otherwise: all 300 test rows list `generator: gpt-5.6-luna`, 270 are `synthetic_generated` and 30 are `synthetic_reviewed` (dataset test split, read 21 December 2026). The labels are the intents the generator was asked to write, so they are model-written, not human. | `provenance.yaml`, dataset |
| Split | Published split kept. Test rows are the held-out set. | `report.md` "Warnings", `ATTRIBUTION.md` |
| Held-out size | 300 | `report.md` |
| Held-out per language | English 142, Hindi 60, Hinglish 98. All three clear the 20-example minimum. | `report.md` |
| Language labels | heuristic-v0 | `report.md` "Warnings" |
| GPU outputs leak check | 300 rows each, no missing ids, no train or validation ids, no duplicates | `results/gpu/manifest.json` |

## 5. Where each model ran

| System | Where it ran | Notes | Source |
| --- | --- | --- | --- |
| baseline, gemini-3.5-flash-lite | Hosted by Google (Gemini API, OpenAI-compatible endpoint), free tier | A free-tier stand-in. The intended frontier model, Gemini Helium, had a 20-request daily quota on this key. | `frontier.yaml`, `ATTRIBUTION.md`, `report.md` |
| keyword-rules | Locally, rule code | | `candidates.yaml` |
| Qwen2.5-0.5B, Qwen2.5-1.5B, Bharat-Tiny-LLM-v2, sarvam-1, SmolLM2-135M, SmolLM2 + CPU LoRA | CPU. The report records the platform as `Linux-6.12.120+-x86_64-with-glibc2.39`. The files do not say whether that CPU was a local machine or a Colab runtime. | | `report.md` "Candidates", "Warnings" |
| Qwen3-4B, Qwen3-8B 4-bit, Qwen3-8B QLoRA | Google Colab GPU runtime, Tesla T4. "not run locally and not a hosted inference API". | | `results/gpu/manifest.json` |

## 6. Method

- **Prompt:** every model got the same system prompt: "Classify the customer support message. Reply with exactly one of these labels and nothing else: ..." followed by the ten labels. (`frontier.yaml`, `candidates.yaml`, `results/gpu/*.yaml`)
- **Settings:** baseline temperature 0, max_tokens 64 (`frontier.yaml`). Local candidates max_new_tokens 16 (`candidates.yaml`). GPU runs: "batched, 16 held-out requests per batch, greedy (do_sample false), thinking disabled, max_new_tokens 16" (`manifest.json`).
- **Scoring:** suite `hinglish-support-intent-v1`. Two must-pass checks: an allowed-label check (weight 1) and an exact label match (weight 3). Quality is the weighted score, so it is higher than plain accuracy. The must-pass rate equals label accuracy here: the baseline's quality is 0.940 and its accuracy is 0.920. (`eval.yaml`, `report.md`)
- **Training:** Qwen3-8B loaded in 4-bit with a QLoRA adapter, r=8, alpha=16, trained on the public synthetic training labels on the Colab T4 runtime. The saved files do not record the training steps, epochs, learning rate or training time. (`results/gpu/qwen3-8b-lora.yaml`, `manifest.json`)
- **Baseline tuning:** the baseline was not tuned. It used the plain one-line prompt above with no examples. **[Opinion]** A tuned prompt or a stronger frontier model could raise the bar the candidates have to clear.
- **Pass rule:** tolerance 0.02 and minimum 20 examples per language (`eval.yaml`). A candidate must stay within 2 points of the baseline on overall quality, on must-pass rate, and on English, Hindi and Hinglish, and must cost less per 1,000 requests. `eval.yaml` sets no `max_latency_p95_ms`, so no latency gate applies. A commercial switch also needs an allowed licence. (`docs/decisions.md` D6, D9)

## 7. Full results

Quality and the intervals are from `examples/hinglish-support/results/report.md`. Latency is p50 sequential latency where the report records it. The GPU runs saved no `latency_ms`, so their cells are blank.

| System | Ran on | Quality | 95% interval | Must-pass | English | Hindi | Hinglish | INR / 1k | Latency p50 (ms) | Passed | Failed checks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini-3.5-flash-lite (baseline) | Hosted, Google | 0.940 | 0.915 to 0.960 | 0.920 | 0.963 | 0.887 | 0.939 | 3.4215 | 747.49 | n/a | n/a |
| Qwen3-8B QLoRA | Colab T4 | 0.963 | 0.945 to 0.980 | 0.950 | 0.963 | 0.950 | 0.969 | 35.5556 | | No | cost |
| Qwen3-8B 4-bit | Colab T4 | 0.843 | 0.802 to 0.875 | 0.790 | 0.836 | 0.812 | 0.870 | 35.5556 | | No | quality, must-pass, all three languages, cost |
| Qwen3-4B | Colab T4 | 0.820 | 0.780 to 0.855 | 0.760 | 0.836 | 0.713 | 0.862 | 35.5556 | | No | quality, must-pass, all three languages, cost |
| Qwen2.5-1.5B-Instruct | CPU | 0.768 | 0.729 to 0.813 | 0.693 | 0.785 | 0.600 | 0.847 | 35.5556 | 975.56 | No | quality, must-pass, all three languages, cost |
| keyword-rules | Local | 0.613 | 0.568 to 0.652 | 0.483 | 0.678 | 0.362 | 0.671 | 0.0 | 0.01 | No | licence unknown, quality, must-pass, all three languages |
| Qwen2.5-0.5B-Instruct | CPU | 0.527 | 0.483 to 0.565 | 0.373 | 0.574 | 0.388 | 0.546 | 35.5556 | 399.23 | No | quality, must-pass, all three languages, cost |
| sarvamai/sarvam-1 | CPU | 0.441 | 0.397 to 0.482 | 0.317 | 0.440 | 0.429 | 0.449 | 35.5556 | 2771.16 | No | licence restricts commercial use, quality, must-pass, all three languages, cost |
| SmolLM2-135M + 80-step CPU LoRA | CPU | 0.032 | 0.020 to 0.048 | 0.013 | 0.012 | 0.058 | 0.043 | 35.5556 | 384.0 | No | licence unknown, quality, must-pass, all three languages, cost |
| Bharat-Tiny-LLM-v2 | CPU | 0.022 | 0.009 to 0.037 | 0.013 | 0.044 | 0.000 | 0.003 | 35.5556 | 2420.73 | No | quality, must-pass, all three languages, cost |
| SmolLM2-135M-Instruct | CPU | 0.017 | 0.006 to 0.031 | 0.010 | 0.019 | 0.008 | 0.018 | 35.5556 | 325.71 | No | licence unknown, quality, must-pass, all three languages, cost |

Paired quality difference for Qwen3-8B QLoRA against the baseline: +0.022, 95% interval +0.003 to +0.045, on 300 examples. **[Fact]** (`report.md`)

Language margins for Qwen3-8B QLoRA against the baseline: English 0.000, Hindi +0.063, Hinglish +0.030. Must-pass +0.030. All are inside or above tolerance. **[Fact]**, computed from `report.md`.

Per-language intervals are also in `report.md`. Hindi has only 60 examples, so its intervals are wide (baseline 0.812 to 0.950, QLoRA 0.887 to 0.988).

## 8. Cost basis

- **Baseline: price table.** gemini-3.5-flash-lite at USD 0.30 input and USD 2.50 output per million tokens, USD/INR 92.23, table dated 2026-12-20. These are paid-tier list prices, so the free-tier run is costed as a production call. (`prices/default.yaml`) The per-request token counts behind INR 3.4215 are not printed in the report.
- **Self-hosted candidates: default GPU table, not measured.** Every self-hosted row has `cost_basis: table`. Table inputs: INR 80 per GPU hour, 40 tokens per second, 32 tokens per request, utilisation 0.5. That gives 40 × 3,600 × 0.5 / 32 = 2,250 requests an hour, and 80 / 2,250 × 1,000 = INR 35.5556 per 1,000. (`prices/default.yaml`, `results/gpu/*.yaml`)
- The report also shows the table cost at other utilisation levels: INR 88.8889 at 0.2 and INR 22.2222 at 0.8. Even at 0.8 the self-hosted cost is above the baseline's INR 3.4215. (`report.md`)
- **No serving quote and no measured serving cost exist** for the GPU runs. Their latency was not recorded, so Pord cannot replace the table with a measured cost. (`manifest.json`, `docs/benchmark.md`)
- **[Opinion]** The cost verdict rests on an illustrative GPU price and throughput, not on a real T4 bill. A measured throughput on batched serving could change the cost line. It should be measured, not assumed.

## 9. Limits

- Synthetic rows. Not a startup export. Not real traffic.
- **Labels are model-written.** `provenance.yaml` records `labels: human`, but every held-out row was generated by `gpt-5.6-luna` and only 30 of 300 are marked reviewed. Under `docs/decisions.md` D9, model-written labels block a switch until a human sample of at least 20 agrees at least 90 percent. No such check exists (`human_checked: 0`). So even with a cheaper serving cost, this run could not support a switch. The checked-in report does not apply this gate, because the provenance file says `human`.
- The QLoRA adapter was trained on rows a frontier model generated. Pord's training-data policy (`docs/decisions.md` D5) flags training on frontier-model outputs. Whether this licence and the generator's terms allow it is a question for the dataset author and a lawyer.
- The baseline is a free-tier stand-in (flash-lite), not the intended frontier model, and its prompt was not tuned.
- Hindi has 60 held-out examples, so its estimates are noisy.
- Language labels use heuristic-v0, which is not validated on real logs (`docs/decisions.md` D7).
- GPU latency, token counts and training settings beyond rank and alpha were not recorded.
- Self-hosted costs come from the default table, not a quote or a measurement.
- The cascade proposals in `report.md` picked their fallback labels on this same held-out set. They are hypotheses that need new data, and this page does not report them as results.
- The CPU runs' host (local or Colab) is not recorded.

## Sources

- `examples/hinglish-support/results/report.md`
- `examples/hinglish-support/results/recommendation.json`
- `examples/hinglish-support/results/provenance.yaml`
- `examples/hinglish-support/results/gpu/manifest.json` and `results/gpu/*.yaml`, `*.jsonl`
- `examples/hinglish-support/eval.yaml`, `frontier.yaml`, `candidates.yaml`, `ATTRIBUTION.md`
- `prices/default.yaml`
- `docs/decisions.md`, `docs/benchmark.md`
