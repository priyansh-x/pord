# First public benchmark

This benchmark uses no customer data.

## Task

Classify a support ticket into `billing`, `refund`, `delivery`, or `other`.

## Languages

English, Hindi in Devanagari, and Hinglish in Latin script.

## Definition of good

The output must be exactly one allowed label, and it must match the human label.

## Pass rule

A candidate passes only if, on the held-out set:

1. Must-pass checks are at least as good as the baseline, within 2 percentage points.
2. Overall label accuracy is not worse than the baseline by more than 2 percentage points.
3. Each language with at least 20 held-out examples is not worse by more than 2 percentage points.
4. Cost per 1,000 requests is lower than the baseline.

A language below 20 held-out examples is reported as insufficient.

## What to compare

1. The current frontier model, using recorded outputs.
2. A prompt or format variant.
3. A small open model.
4. An Indian open model.
5. A LoRA-trained small model, only if the cheaper options fail and the training data is allowed.

The example shipped with version 0 is a synthetic dry run of this loop. It is not the public benchmark result. The benchmark result requires real model runs on a labelled set.

## Practice result on the public synthetic set

This is a practice run on `Sachin-099/hinglish-support-intents-india`, not a startup export. Held-out size is 300. The recommendation is do not switch.

| Candidate | Quality | Notes |
| --- | --- | --- |
| gemini-3.5-flash-lite baseline | 0.940 | Free-tier stand-in. Helium hit a 20 request daily quota. |
| keyword rules | 0.613 | Cheaper, and worse on every language. |
| Qwen2.5-0.5B-Instruct | 0.527 | CPU. Hindi 0.388. Often predicted `wrong_or_damaged_item`. |
| Qwen2.5-1.5B-Instruct | 0.768 | CPU. English 0.785, Hindi 0.600, Hinglish 0.847. Still outside the pass rule. |
| sarvamai/sarvam-1 | 0.441 | CPU. Hindi 0.429. Often predicted `cancel_order` or `payment_failed`. The model licence is the Sarvam AI Research License, not Apache-2.0. |
| Bharat-Tiny-LLM-v2 | 0.022 | CPU. Usually did not emit one allowed label. Hindi 0.000. |
| SmolLM2-135M-Instruct | 0.017 | CPU. |
| Same SmolLM2 after 80 CPU LoRA steps | 0.032 | Not a GPU training result. |

Self-hosted costs in that report use the default GPU price table. At those defaults, the local models cost more per 1,000 requests than the flash-lite baseline. A later GPU LoRA run can replace the CPU training row.
