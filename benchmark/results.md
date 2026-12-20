# Benchmark results

This draft scores complete 300-row runs on the public synthetic held-out set.
It is not a decision about a real startup's traffic. It has not been published.

Do not switch. No cheaper candidate passed the held-out comparison.

Pass rule: stay within 2 percentage points of the baseline overall, on must-pass,
and on each language with at least 20 held-out examples, and cost less per 1,000
requests than the baseline. A partial sample is not scored.

Self-hosted decision cost uses the default GPU table at utilisation 0.5, unless a
measured serving cost or a real GPU quote is recorded. Hosted models use paid list
prices even when the run itself was free. Gemma 4 has no paid list price on the
Gemini pricing page, so its cost cannot be compared.

| id | n | quality | must-pass | en | hi | hinglish | cost INR/1k | cost basis | latency p50 ms | where | pass |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gemini-3.5-flash-lite | 300 | 0.94 | 0.92 | 0.963 | 0.8875 | 0.9388 | 3.4215 | paid list price | 747.49 | hosted by Gemini API | baseline |
| bharat-tiny-v2 | 300 | 0.0217 | 0.0133 | 0.044 | 0.0 | 0.0026 | 35.5556 | default GPU table | 2420.73 | local CPU | False |
| bharat-tiny-v3 | 300 | 0.0525 | 0.04 | 0.037 | 0.0792 | 0.0587 | 35.5556 | default GPU table | 2761.54 | local CPU | False |
| gemma-4-26b-a4b-it | 300 | 0.96 | 0.9467 | 0.9736 | 0.9375 | 0.9541 | not compared | no paid list price published; cost cannot be compared | 671.06 | hosted by Gemini API | False |
| keyword-rules | 300 | 0.6125 | 0.4833 | 0.6778 | 0.3625 | 0.6709 | 0.0 | local rules, zero token price | 0.01 | local CPU | False |
| qwen-0.5b | 300 | 0.5275 | 0.3733 | 0.5739 | 0.3875 | 0.5459 | 35.5556 | default GPU table | 399.23 | local CPU | False |
| qwen-1.5b | 300 | 0.7683 | 0.6933 | 0.7852 | 0.6 | 0.8469 | 35.5556 | default GPU table | 975.56 | local CPU | False |
| qwen3-4b | 300 | 0.82 | 0.76 | 0.8363 | 0.7125 | 0.8622 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| qwen3-8b-4bit | 300 | 0.8425 | 0.79 | 0.8363 | 0.8125 | 0.8699 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| qwen3-8b-lora | 300 | 0.9625 | 0.95 | 0.963 | 0.95 | 0.9694 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| sarvam-1 | 300 | 0.4408 | 0.3167 | 0.4401 | 0.4292 | 0.449 | 35.5556 | default GPU table | 2771.16 | local CPU | False |
| smollm-local | 300 | 0.0167 | 0.01 | 0.0194 | 0.0083 | 0.0179 | 35.5556 | default GPU table | 325.71 | local CPU | False |

## Pass or fail reasons

- gemini-3.5-flash-lite: baseline
- bharat-tiny-v2: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- bharat-tiny-v3: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- gemma-4-26b-a4b-it: cost could not be compared
- keyword-rules: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance
- qwen-0.5b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen-1.5b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-4b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-4bit: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-lora: cost per 1,000 requests is not lower than the baseline
- sarvam-1: Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-local: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline

## Self-hosted cost by utilisation

These figures use the default GPU table in prices/default.yaml: INR 80 per hour.
They are not a measured serving cost and not a live GPU quote.

| id | utilisation 0.2 | utilisation 0.5 | utilisation 0.8 |
| --- | --- | --- | --- |
| bharat-tiny-v2 | 88.8889 | 35.5556 | 22.2222 |
| bharat-tiny-v3 | 88.8889 | 35.5556 | 22.2222 |
| qwen-0.5b | 88.8889 | 35.5556 | 22.2222 |
| qwen-1.5b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-4b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-8b-4bit | 88.8889 | 35.5556 | 22.2222 |
| qwen3-8b-lora | 88.8889 | 35.5556 | 22.2222 |
| sarvam-1 | 88.8889 | 35.5556 | 22.2222 |
| smollm-local | 88.8889 | 35.5556 | 22.2222 |

Language sample sizes on this held-out set: English 142, Hindi 60, Hinglish 98.
The machine-readable table is benchmark/results.csv.
