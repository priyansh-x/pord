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
| Qwen3-4B | 0.820 | Colab Tesla T4. Must-pass 0.760. Below the baseline on every language. |
| Qwen3-8B, 4-bit | 0.843 | Colab Tesla T4. Must-pass 0.790. Below the baseline on every language. |
| Qwen3-8B with QLoRA | 0.963 | Colab Tesla T4. Must-pass 0.950. English 0.963, Hindi 0.950, Hinglish 0.969. Paired quality difference versus the baseline is +0.022, with a 95% interval from +0.003 to +0.045. |

## SentiMix Hinglish

The real-tweet task is `examples/sentimix-hinglish`. It uses the SemEval-2020 Task 9 Hinglish release, CC BY 4.0. The published test split of 3,000 tweets is the held-out set. Handles are replaced with `@user` in the working copy. Word-level tags mark 2,999 held-out tweets as Hinglish. The free Gemini flash-lite quota is 500 requests per day, so the full baseline waits for that quota to reset. Candidate scores on the 3,000 held-out tweets, before that baseline, are:

| Candidate | Quality | Must-pass |
| --- | --- | --- |
| sentiment word rules | 0.597 | 0.462 |
| Qwen2.5-0.5B-Instruct | 0.614 | 0.485 |
| Qwen2.5-1.5B-Instruct | 0.674 | 0.566 |

These candidate scores are not a switch decision. The checked-in report is written after the baseline run.

Self-hosted costs in the synthetic practice report use the default GPU price table. At those defaults, every self-hosted candidate costs INR 35.56 per 1,000 requests, and the flash-lite baseline costs INR 3.42. The Qwen3-8B LoRA run passed the quality checks and failed only the cost check. The exported GPU files did not include per-request latency, so the report cannot yet replace the default table with a measured serving cost.
