# Pord report: support-intent

Do not switch. No cheaper candidate passed the held-out comparison.

Eval suite: hinglish-support-intent-v1. Held-out examples: 300.
Price table date: 2026-12-20. USD/INR: 92.23.

## Candidates

- baseline: quality 0.940 (95% interval 0.915 to 0.960), n=300, cost INR 3.4215/1k, latency p50 747.49 ms
  - en: 0.963 on 142 examples (0.931 to 0.989)
  - hi: 0.887 on 60 examples (0.812 to 0.950)
  - hinglish: 0.939 on 98 examples (0.893 to 0.977)
- keyword-rules: quality 0.613 (95% interval 0.568 to 0.652), n=300, cost INR 0.0/1k, latency p50 0.01 ms
  - en: 0.678 on 142 examples (0.620 to 0.741)
  - hi: 0.362 on 60 examples (0.300 to 0.438)
  - hinglish: 0.671 on 98 examples (0.587 to 0.740)
- smollm-local: quality 0.017 (95% interval 0.006 to 0.031), n=300, cost INR 35.5556/1k, latency p50 325.71 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - en: 0.019 on 142 examples (0.004 to 0.044)
  - hi: 0.008 on 60 examples (0.000 to 0.021)
  - hinglish: 0.018 on 98 examples (0.003 to 0.043)
- smollm-lora: quality 0.032 (95% interval 0.020 to 0.048), n=300, cost INR 35.5556/1k, latency p50 384.0 ms
  - self-hosted cost by utilisation: 0.2: INR 88.8889, 0.5: INR 35.5556, 0.8: INR 22.2222
  - en: 0.012 on 142 examples (0.002 to 0.030)
  - hi: 0.058 on 60 examples (0.033 to 0.083)
  - hinglish: 0.043 on 98 examples (0.013 to 0.077)

## Why

- keyword-rules did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance
- smollm-local did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-lora did not pass: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline

## Warnings

- Split was taken from the published split field, not from pord's seeded split.
- This run uses the public synthetic dataset Sachin-099/hinglish-support-intents-india, CC BY 4.0. It is not a startup export.
- The free Gemini Helium quota on this key was 20 requests per day, so the held-out baseline used gemini-3.5-flash-lite.
- Language labels are heuristic-v0. Self-hosted costs use the default GPU price table, not a measured bill.

## Rollout plan

A person approves each stage. The local proxy can then:
1. Keep the current model as the fallback.
2. Shadow the new bundle on a copy of live requests.
3. Send about 5 percent of traffic, then 25, then 50, then 100, recording who approved each step.
4. Fall back on timeout, error, or an invalid label.
5. Roll back by sending the task to the previous route.

Language labels in this report come from heuristic-v0 and should be checked on a sample.
