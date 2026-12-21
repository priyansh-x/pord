# Support intent classification in English, Hindi and Hinglish: do not switch

**Scope:** a public, synthetic practice set. This is not a decision about any real startup's traffic. A startup's own export, prices and serving quote could give a different answer.

## 1. Verdict

**Do not switch.** Cursor scored 42 systems on all 300 held-out rows through Pord. None passed. **[Fact]** (`sources/cursor-support-intent-benchmark-2026-12-21.md`; `examples/hinglish-support/results/recommendation.json`, `"decision": "do_not_switch"`)

Three candidates came close, and each was stopped by a different gate:

| Candidate | Ran on | Quality vs baseline | Stopped by | Source |
| --- | --- | --- | --- | --- |
| gemini-3.1-flash-lite | Hosted, Google | 0.945 vs 0.940, every language within tolerance, cheaper (INR 2.6147 vs 3.4215) | Licence: Pord treats the string "Gemini API terms" as unclear for a commercial switch | `sources/cursor-support-intent-benchmark-2026-12-21.md` |
| Qwen3-8B + LoRA | Colab T4 | 0.9625, every language within tolerance or better | Cost: INR 35.5556 on the default GPU table vs 3.4215 | `sources/cursor-support-intent-benchmark-2026-12-21.md`, `report.md` |
| Gemma 4 26B A4B and 31B | Hosted, Google | 0.960 and 0.965, every language at or above baseline | Cost cannot be compared: Google publishes no paid price for Gemma 4 | `sources/cursor-support-intent-benchmark-2026-12-21.md` |

**[Opinion]** gemini-3.1-flash-lite cleared every number in the pass rule. It fails on a licence label, not on quality or price. A startup already on the Gemini API has accepted the same terms for the baseline, so Pord's licence check probably blocks this case too strictly. That is a product question for Cursor. It does not change the verdict here, and this page does not soften it.

A second gate would block any switch anyway: the held-out labels were written by a model and no human check exists (section 9).

**Who did this work:** Cursor ran all 42 scored systems, including reusing the saved Colab T4 Qwen3 outputs, and wrote the source report. This page restates Cursor's numbers, checks them against the repo files where those exist, and adds the label-provenance finding.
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

| Systems | Where they ran | Source |
| --- | --- | --- |
| Baseline gemini-3.5-flash-lite, gemini-3.1-flash-lite, Gemma 4 26B A4B, Gemma 4 31B | Hosted by Google (Gemini API), free tier. Hosted Gemma is an open model served by Google, not a local run. | `sources/cursor-support-intent-benchmark-2026-12-21.md` |
| Keyword rules and 34 open models (Qwen, Qwen3, Qwen3.5, Granite, Phi, Gemma 4 E2B, Ministral, SmolLM, Falcon, Sarvam, Bharat-Tiny, Navarasa, MiniCPM, TinyLlama) | Locally on CPU, on Cursor's machine: Python 3.12.3, torch 2.16.0+cpu, transformers 5.27.1, bfloat16 for models about 2B and above | `sources/cursor-support-intent-benchmark-2026-12-21.md` "Reproducibility" |
| Qwen3-4B, Qwen3-8B 4-bit, Qwen3-8B + LoRA | Google Colab, Tesla T4 GPU. Saved outputs, reused by Cursor. | `results/gpu/manifest.json`, `sources/cursor-support-intent-benchmark-2026-12-21.md` |
## 6. Method

- **Prompt:** every model got the same system prompt: "Classify the customer support message. Reply with exactly one of these labels and nothing else: ..." followed by the ten labels. (`frontier.yaml`, `candidates.yaml`, `results/gpu/*.yaml`)
- **Settings:** baseline temperature 0, max_tokens 64 (`frontier.yaml`). Local candidates max_new_tokens 16 (`candidates.yaml`). GPU runs: "batched, 16 held-out requests per batch, greedy (do_sample false), thinking disabled, max_new_tokens 16" (`manifest.json`).
- **Scoring:** suite `hinglish-support-intent-v1`. Two must-pass checks: an allowed-label check (weight 1) and an exact label match (weight 3). Quality is the weighted score, so it is higher than plain accuracy. The must-pass rate equals label accuracy here: the baseline's quality is 0.940 and its accuracy is 0.920. (`eval.yaml`, `report.md`)
- **Training:** Qwen3-8B loaded in 4-bit with a QLoRA adapter, r=8, alpha=16, trained on the public synthetic training labels on the Colab T4 runtime. The saved files do not record the training steps, epochs, learning rate or training time. (`results/gpu/qwen3-8b-lora.yaml`, `manifest.json`)
- **Baseline tuning:** the baseline was not tuned. It used the plain one-line prompt above with no examples. **[Opinion]** A tuned prompt or a stronger frontier model could raise the bar the candidates have to clear.
- **Pass rule:** tolerance 0.02 and minimum 20 examples per language (`eval.yaml`). A candidate must stay within 2 points of the baseline on overall quality, on must-pass rate, and on English, Hindi and Hinglish, and must cost less per 1,000 requests. `eval.yaml` sets no `max_latency_p95_ms`, so no latency gate applies. A commercial switch also needs an allowed licence. (`docs/decisions.md` D6, D9)

## 7. Full results

All 42 scored systems, sorted by quality. Every row is a complete 300-row run scored by Pord. Numbers are copied from Cursor's report (`sources/cursor-support-intent-benchmark-2026-12-21.md`). The raw table it names, `benchmark/results.csv`, and the per-run output files under `benchmark/` were not on any pushed branch when this page was written, so the saved report copy is the citation for rows not also in `examples/hinglish-support/results/`.

| System | Ran on | Quality | Must-pass | English | Hindi | Hinglish | INR / 1k | Latency p50 (ms) | Passed | Failed on |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini-3.5-flash-lite | Hosted, Google | 0.94 | 0.92 | 0.963 | 0.8875 | 0.9388 | 3.4215 | 747.49 | baseline | n/a |
| gemma-4-31b-it | Hosted, Google | 0.965 | 0.9533 | 0.9789 | 0.9375 | 0.9617 | not compared | 50687.45 | No | cost cannot be compared (no paid price) |
| qwen3-8b-lora | Colab T4 | 0.9625 | 0.95 | 0.963 | 0.95 | 0.9694 | 35.5556 | not measured | No | cost (only failure) |
| gemma-4-26b-a4b-it | Hosted, Google | 0.96 | 0.9467 | 0.9736 | 0.9375 | 0.9541 | not compared | 671.06 | No | cost cannot be compared (no paid price) |
| gemini-3.1-flash-lite | Hosted, Google | 0.945 | 0.9267 | 0.963 | 0.8875 | 0.9541 | 2.6147 | 519.3 | No | licence unclear (only failure) |
| gemma-4-e2b | Local CPU (Cursor) | 0.8975 | 0.8633 | 0.9366 | 0.7875 | 0.9082 | 35.5556 | 645.3 | No | quality, must-pass, all three languages, cost |
| granite-4.0-h-micro | Local CPU (Cursor) | 0.86 | 0.8133 | 0.8838 | 0.775 | 0.8776 | 35.5556 | 1573.4 | No | quality, must-pass, all three languages, cost |
| qwen3-8b-4bit | Colab T4 | 0.8425 | 0.79 | 0.8363 | 0.8125 | 0.8699 | 35.5556 | not measured | No | quality, must-pass, all three languages, cost |
| qwen2.5-3b | Local CPU (Cursor) | 0.8325 | 0.7767 | 0.8627 | 0.75 | 0.8393 | 35.5556 | 745.38 | No | licence restricts commercial use, quality, cost |
| granite-4.0-micro | Local CPU (Cursor) | 0.82 | 0.76 | 0.831 | 0.775 | 0.8316 | 35.5556 | 833.12 | No | quality, must-pass, all three languages, cost |
| qwen3-4b | Colab T4 | 0.82 | 0.76 | 0.8363 | 0.7125 | 0.8622 | 35.5556 | not measured | No | quality, must-pass, all three languages, cost |
| phi-4-mini | Local CPU (Cursor) | 0.8192 | 0.76 | 0.8398 | 0.7625 | 0.824 | 35.5556 | 869.14 | No | quality, must-pass, all three languages, cost |
| phi-3.5-mini | Local CPU (Cursor) | 0.8008 | 0.74 | 0.8134 | 0.675 | 0.8597 | 35.5556 | 1255.02 | No | quality, must-pass, all three languages, cost |
| qwen3.5-2b | Local CPU (Cursor) | 0.795 | 0.7267 | 0.868 | 0.6375 | 0.7857 | 35.5556 | 768.43 | No | quality, must-pass, all three languages, cost |
| ministral-3-3b | Local CPU (Cursor) | 0.7875 | 0.7167 | 0.8204 | 0.7875 | 0.7398 | 35.5556 | 1014.74 | No | quality, must-pass, all three languages, cost |
| smollm3-3b | Local CPU (Cursor) | 0.7817 | 0.71 | 0.7975 | 0.675 | 0.824 | 35.5556 | 894.79 | No | quality, must-pass, all three languages, cost |
| qwen-1.5b | Local CPU (Cursor) | 0.7683 | 0.6933 | 0.7852 | 0.6 | 0.8469 | 35.5556 | 975.56 | No | quality, must-pass, all three languages, cost |
| granite-4.0-1b | Local CPU (Cursor) | 0.7617 | 0.6867 | 0.7676 | 0.7083 | 0.7857 | 35.5556 | 1103.01 | No | quality, must-pass, all three languages, cost |
| granite-3.3-2b | Local CPU (Cursor) | 0.7592 | 0.6867 | 0.7782 | 0.7083 | 0.7628 | 35.5556 | 820.42 | No | quality, must-pass, all three languages, cost |
| phi-3-mini | Local CPU (Cursor) | 0.7467 | 0.6933 | 0.7852 | 0.5833 | 0.7908 | 35.5556 | 1184.29 | No | quality, must-pass, all three languages, cost |
| falcon3-3b | Local CPU (Cursor) | 0.735 | 0.6467 | 0.7676 | 0.4875 | 0.8393 | 35.5556 | 796.6 | No | licence unclear, quality, cost |
| granite-4.2-3b | Local CPU (Cursor) | 0.7325 | 0.6433 | 0.7465 | 0.5875 | 0.801 | 35.5556 | 1040.43 | No | quality, must-pass, all three languages, cost |
| qwen2.5-coder-1.5b | Local CPU (Cursor) | 0.675 | 0.57 | 0.7183 | 0.425 | 0.7653 | 35.5556 | 900.3 | No | quality, must-pass, all three languages, cost |
| qwen3-1.7b | Local CPU (Cursor) | 0.635 | 0.5133 | 0.6514 | 0.575 | 0.648 | 35.5556 | 1075.7 | No | quality, must-pass, all three languages, cost |
| qwen3.5-0.8b | Local CPU (Cursor) | 0.6233 | 0.5 | 0.6602 | 0.5375 | 0.6224 | 35.5556 | 669.17 | No | quality, must-pass, all three languages, cost |
| keyword-rules | Local CPU (Cursor) | 0.6125 | 0.4833 | 0.6778 | 0.3625 | 0.6709 | 0.0 | 0.01 | No | quality, must-pass, all three languages |
| qwen-0.5b | Local CPU (Cursor) | 0.5275 | 0.3733 | 0.5739 | 0.3875 | 0.5459 | 35.5556 | 399.23 | No | quality, must-pass, all three languages, cost |
| falcon3-1b | Local CPU (Cursor) | 0.5142 | 0.3567 | 0.5352 | 0.3542 | 0.5816 | 35.5556 | 1054.59 | No | licence unclear, quality, cost |
| smollm-1.7b | Local CPU (Cursor) | 0.4792 | 0.3133 | 0.5176 | 0.3125 | 0.5255 | 35.5556 | 1263.56 | No | quality, must-pass, all three languages, cost |
| sarvam-1 | Local CPU (Cursor) | 0.4408 | 0.3167 | 0.4401 | 0.4292 | 0.449 | 35.5556 | 2771.16 | No | licence restricts commercial use, quality, cost |
| granite-4.0-h-1b | Local CPU (Cursor) | 0.44 | 0.2533 | 0.4665 | 0.4 | 0.426 | 35.5556 | 1418.19 | No | quality, must-pass, all three languages, cost |
| minicpm5-1b | Local CPU (Cursor) | 0.4242 | 0.25 | 0.4489 | 0.3792 | 0.4158 | 35.5556 | 680.81 | No | quality, must-pass, all three languages, cost |
| granite-4.0-h-350m | Local CPU (Cursor) | 0.4067 | 0.22 | 0.419 | 0.3333 | 0.4337 | 35.5556 | 800.13 | No | quality, must-pass, all three languages, cost |
| qwen3-0.6b | Local CPU (Cursor) | 0.3 | 0.0667 | 0.3239 | 0.3125 | 0.2577 | 35.5556 | 411.21 | No | quality, must-pass, all three languages, cost |
| smollm-360m | Local CPU (Cursor) | 0.2842 | 0.1133 | 0.2764 | 0.325 | 0.2704 | 35.5556 | 507.79 | No | quality, must-pass, all three languages, cost |
| navarasa-2b | Local CPU (Cursor) | 0.0567 | 0.04 | 0.0176 | 0.0708 | 0.1046 | 35.5556 | 3586.94 | No | licence unclear, quality, cost |
| bharat-tiny-v3 | Local CPU (Cursor) | 0.0525 | 0.04 | 0.037 | 0.0792 | 0.0587 | 35.5556 | 2761.54 | No | quality, must-pass, all three languages, cost |
| bharat-tiny-v1-fused | Local CPU (Cursor) | 0.0517 | 0.0333 | 0.0669 | 0.0083 | 0.0561 | 35.5556 | 2345.12 | No | quality, must-pass, all three languages, cost |
| bharat-tiny-v2 | Local CPU (Cursor) | 0.0217 | 0.0133 | 0.044 | 0.0 | 0.0026 | 35.5556 | 2420.73 | No | quality, must-pass, all three languages, cost |
| smollm-local | Local CPU (Cursor) | 0.0167 | 0.01 | 0.0194 | 0.0083 | 0.0179 | 35.5556 | 325.71 | No | quality, must-pass, all three languages, cost |
| tinyllama-1.1b | Local CPU (Cursor) | 0.0075 | 0.0 | 0.007 | 0.0125 | 0.0051 | 35.5556 | 1793.09 | No | quality, must-pass, all three languages, cost |
| sarvam-2b-v0.5 | Local CPU (Cursor) | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 35.5556 | 3779.08 | No | licence restricts commercial use, quality, cost |

Paired quality difference for Qwen3-8B + LoRA against the baseline: +0.022, 95% interval +0.003 to +0.045, on 300 examples. **[Fact]** (`report.md`)

Hindi has only 60 held-out examples, so its numbers are noisy (baseline Hindi interval 0.812 to 0.950, `report.md`).

**What the table shows [Fact, from the table]:**
- Best local CPU model: Gemma 4 E2B at 0.8975, 4.25 points below the baseline. Next: Granite 4.0 H Micro 0.860, Qwen2.5-3B 0.8325.
- No untrained local or Colab model came within 2 points on any language set.
- The Indian open models did worst: sarvam-1 0.4408, Navarasa 2B 0.0567, Bharat-Tiny v1 to v3 at or below 0.0525, sarvam-2b-v0.5 0.0.
- LoRA lifted Qwen3-8B from 0.8425 to 0.9625.

### Not scored (32 of 74 on the roster)

A skipped model is not a score. Reasons, from `sources/cursor-support-intent-benchmark-2026-12-21.md`:

| Reason | Models |
| --- | --- |
| Needs a GPU (Colab sign-in) | Gemma 4 E4B, Gemma 4 12B, Qwen3.5-4B, Qwen3.5-9B |
| No key, and the free quota is below 300 even with one | Groq gpt-oss-20b, gpt-oss-120b, qwen3.8-27b (100 a day); OpenRouter free (50 a day) |
| Gemini free quota below 300; partial files not scored | gemini-helium, 3.8-flash, 3-flash-preview (16 rows saved), 3.6-flash (4), 3.5-flash (2), 3.7-flash, 2.5-flash, 3.1-flash-lite-preview (169), 4-helium |
| Other hosted errors | gemini-4-hydrogen (503), flash-latest (timeouts), 2.5-flash-lite, 2.5-pro and 4-argon (404, retired), 4-carbon, 4-neon and omni-1.2-flash (not on free tier) |
| Gated download, no Hugging Face token | Gemma 3 1B, Llama 3.2 1B, Gemma 3n E2B, Airavata |
| Licence not permissive | LFM2.5 1.2B |
| Would not load | Bharat-Tiny v1 (MLX checkpoint; the fp16 fused version was scored), MiniCPM4 0.5B |
## 8. Cost basis

- **Baseline: price table.** gemini-3.5-flash-lite at USD 0.30 input and USD 2.50 output per million tokens, USD/INR 92.23, table dated 2026-12-20. These are paid-tier list prices, so the free-tier run is costed as a production call. (`prices/default.yaml`) The per-request token counts behind INR 3.4215 are not printed in the report.
- **gemini-3.1-flash-lite: price table.** USD 0.25 input and USD 1.50 output per million tokens, from the Gemini pricing page as recorded by Cursor. **[Vendor claim]** (`sources/cursor-support-intent-benchmark-2026-12-21.md`, "Vendor claims")
- **Hosted Gemma 4: no price.** Google lists Gemma 4 as free on the free tier and the paid tier as not available, so Pord cannot compare its cost. **[Vendor claim]** (same file)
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
- **Training data conflict.** Cursor's report says the LoRA adapter used no frontier-model outputs. But the training labels come from the same generator as the test labels (`gpt-5.6-luna`), so under D5 the adapter was in effect trained on frontier-model outputs.
- Saved CPU and baseline runs kept only the parsed label, so their `raw_output` repeats it ({SRC}).
- Gemini quotas, not choice, decided which hosted models were scored.

## Sources

- `examples/hinglish-support/results/report.md`
- `examples/hinglish-support/results/recommendation.json`
- `examples/hinglish-support/results/provenance.yaml`
- `examples/hinglish-support/results/gpu/manifest.json` and `results/gpu/*.yaml`, `*.jsonl`
- `examples/hinglish-support/eval.yaml`, `frontier.yaml`, `candidates.yaml`, `ATTRIBUTION.md`
- `prices/default.yaml`
- `docs/decisions.md`, `docs/benchmark.md`
- `sources/cursor-support-intent-benchmark-2026-12-21.md`: Cursor's unpublished benchmark draft, saved unchanged on 21 December 2026
