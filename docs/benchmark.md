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
