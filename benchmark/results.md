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
| bharat-tiny-v1-fused | 300 | 0.0517 | 0.0333 | 0.0669 | 0.0083 | 0.0561 | 35.5556 | default GPU table | 2345.12 | local CPU | False |
| bharat-tiny-v2 | 300 | 0.0217 | 0.0133 | 0.044 | 0.0 | 0.0026 | 35.5556 | default GPU table | 2420.73 | local CPU | False |
| bharat-tiny-v3 | 300 | 0.0525 | 0.04 | 0.037 | 0.0792 | 0.0587 | 35.5556 | default GPU table | 2761.54 | local CPU | False |
| falcon3-1b | 300 | 0.5142 | 0.3567 | 0.5352 | 0.3542 | 0.5816 | 35.5556 | default GPU table | 1054.59 | local CPU | False |
| falcon3-3b | 300 | 0.735 | 0.6467 | 0.7676 | 0.4875 | 0.8393 | 35.5556 | default GPU table | 796.6 | local CPU | False |
| gemini-3.1-flash-lite | 300 | 0.945 | 0.9267 | 0.963 | 0.8875 | 0.9541 | 2.6147 | paid list price | 519.3 | hosted by Gemini API | False |
| gemma-4-26b-a4b-it | 300 | 0.96 | 0.9467 | 0.9736 | 0.9375 | 0.9541 | not compared | no paid list price published; cost cannot be compared | 671.06 | hosted by Gemini API | False |
| gemma-4-31b-it | 300 | 0.965 | 0.9533 | 0.9789 | 0.9375 | 0.9617 | not compared | no paid list price published; cost cannot be compared | 50687.45 | hosted by Gemini API | False |
| gemma-4-e2b | 300 | 0.8975 | 0.8633 | 0.9366 | 0.7875 | 0.9082 | 35.5556 | default GPU table | 645.3 | local CPU | False |
| granite-3.3-2b | 300 | 0.7592 | 0.6867 | 0.7782 | 0.7083 | 0.7628 | 35.5556 | default GPU table | 820.42 | local CPU | False |
| granite-4.0-1b | 300 | 0.7617 | 0.6867 | 0.7676 | 0.7083 | 0.7857 | 35.5556 | default GPU table | 1103.01 | local CPU | False |
| granite-4.0-h-1b | 300 | 0.44 | 0.2533 | 0.4665 | 0.4 | 0.426 | 35.5556 | default GPU table | 1418.19 | local CPU | False |
| granite-4.0-h-350m | 300 | 0.4067 | 0.22 | 0.419 | 0.3333 | 0.4337 | 35.5556 | default GPU table | 800.13 | local CPU | False |
| granite-4.0-h-micro | 300 | 0.86 | 0.8133 | 0.8838 | 0.775 | 0.8776 | 35.5556 | default GPU table | 1573.4 | local CPU | False |
| granite-4.0-micro | 300 | 0.82 | 0.76 | 0.831 | 0.775 | 0.8316 | 35.5556 | default GPU table | 833.12 | local CPU | False |
| granite-4.2-3b | 300 | 0.7325 | 0.6433 | 0.7465 | 0.5875 | 0.801 | 35.5556 | default GPU table | 1040.43 | local CPU | False |
| keyword-rules | 300 | 0.6125 | 0.4833 | 0.6778 | 0.3625 | 0.6709 | 0.0 | local rules, zero token price | 0.01 | local CPU | False |
| minicpm5-1b | 300 | 0.4242 | 0.25 | 0.4489 | 0.3792 | 0.4158 | 35.5556 | default GPU table | 680.81 | local CPU | False |
| ministral-3-3b | 300 | 0.7875 | 0.7167 | 0.8204 | 0.7875 | 0.7398 | 35.5556 | default GPU table | 1014.74 | local CPU | False |
| navarasa-2b | 300 | 0.0567 | 0.04 | 0.0176 | 0.0708 | 0.1046 | 35.5556 | default GPU table | 3586.94 | local CPU | False |
| phi-3-mini | 300 | 0.7467 | 0.6933 | 0.7852 | 0.5833 | 0.7908 | 35.5556 | default GPU table | 1184.29 | local CPU | False |
| phi-3.5-mini | 300 | 0.8008 | 0.74 | 0.8134 | 0.675 | 0.8597 | 35.5556 | default GPU table | 1255.02 | local CPU | False |
| phi-4-mini | 300 | 0.8192 | 0.76 | 0.8398 | 0.7625 | 0.824 | 35.5556 | default GPU table | 869.14 | local CPU | False |
| qwen-0.5b | 300 | 0.5275 | 0.3733 | 0.5739 | 0.3875 | 0.5459 | 35.5556 | default GPU table | 399.23 | local CPU | False |
| qwen-1.5b | 300 | 0.7683 | 0.6933 | 0.7852 | 0.6 | 0.8469 | 35.5556 | default GPU table | 975.56 | local CPU | False |
| qwen2.5-3b | 300 | 0.8325 | 0.7767 | 0.8627 | 0.75 | 0.8393 | 35.5556 | default GPU table | 745.38 | local CPU | False |
| qwen2.5-coder-1.5b | 300 | 0.675 | 0.57 | 0.7183 | 0.425 | 0.7653 | 35.5556 | default GPU table | 900.3 | local CPU | False |
| qwen3-0.6b | 300 | 0.3 | 0.0667 | 0.3239 | 0.3125 | 0.2577 | 35.5556 | default GPU table | 411.21 | local CPU | False |
| qwen3-1.7b | 300 | 0.635 | 0.5133 | 0.6514 | 0.575 | 0.648 | 35.5556 | default GPU table | 1075.7 | local CPU | False |
| qwen3-4b | 300 | 0.82 | 0.76 | 0.8363 | 0.7125 | 0.8622 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| qwen3-8b-4bit | 300 | 0.8425 | 0.79 | 0.8363 | 0.8125 | 0.8699 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| qwen3-8b-lora | 300 | 0.9625 | 0.95 | 0.963 | 0.95 | 0.9694 | 35.5556 | default GPU table | not measured | Colab Tesla T4 | False |
| qwen3.5-0.8b | 300 | 0.6233 | 0.5 | 0.6602 | 0.5375 | 0.6224 | 35.5556 | default GPU table | 669.17 | local CPU | False |
| qwen3.5-2b | 300 | 0.795 | 0.7267 | 0.868 | 0.6375 | 0.7857 | 35.5556 | default GPU table | 768.43 | local CPU | False |
| sarvam-1 | 300 | 0.4408 | 0.3167 | 0.4401 | 0.4292 | 0.449 | 35.5556 | default GPU table | 2771.16 | local CPU | False |
| sarvam-2b-v0.5 | 300 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 35.5556 | default GPU table | 3779.08 | local CPU | False |
| smollm-1.7b | 300 | 0.4792 | 0.3133 | 0.5176 | 0.3125 | 0.5255 | 35.5556 | default GPU table | 1263.56 | local CPU | False |
| smollm-360m | 300 | 0.2842 | 0.1133 | 0.2764 | 0.325 | 0.2704 | 35.5556 | default GPU table | 507.79 | local CPU | False |
| smollm-local | 300 | 0.0167 | 0.01 | 0.0194 | 0.0083 | 0.0179 | 35.5556 | default GPU table | 325.71 | local CPU | False |
| smollm3-3b | 300 | 0.7817 | 0.71 | 0.7975 | 0.675 | 0.824 | 35.5556 | default GPU table | 894.79 | local CPU | False |
| tinyllama-1.1b | 300 | 0.0075 | 0.0 | 0.007 | 0.0125 | 0.0051 | 35.5556 | default GPU table | 1793.09 | local CPU | False |

## Pass or fail reasons

- gemini-3.5-flash-lite: baseline
- bharat-tiny-v1-fused: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- bharat-tiny-v2: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- bharat-tiny-v3: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- falcon3-1b: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- falcon3-3b: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- gemini-3.1-flash-lite: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.
- gemma-4-26b-a4b-it: cost could not be compared
- gemma-4-31b-it: cost could not be compared
- gemma-4-e2b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-3.3-2b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.0-1b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.0-h-1b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.0-h-350m: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.0-h-micro: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.0-micro: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- granite-4.2-3b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- keyword-rules: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance
- minicpm5-1b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- ministral-3-3b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- navarasa-2b: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- phi-3-mini: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- phi-3.5-mini: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- phi-4-mini: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen-0.5b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen-1.5b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen2.5-3b: Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen2.5-coder-1.5b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-0.6b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-1.7b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-4b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-4bit: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3-8b-lora: cost per 1,000 requests is not lower than the baseline
- qwen3.5-0.8b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- qwen3.5-2b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- sarvam-1: Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- sarvam-2b-v0.5: Licence restricts commercial use, so this candidate cannot be recommended for a commercial switch.; must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-1.7b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-360m: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm-local: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- smollm3-3b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline
- tinyllama-1.1b: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance; cost per 1,000 requests is not lower than the baseline

## Self-hosted cost by utilisation

These figures use the default GPU table in prices/default.yaml: INR 80 per hour.
They are not a measured serving cost and not a live GPU quote.

| id | utilisation 0.2 | utilisation 0.5 | utilisation 0.8 |
| --- | --- | --- | --- |
| bharat-tiny-v1-fused | 88.8889 | 35.5556 | 22.2222 |
| bharat-tiny-v2 | 88.8889 | 35.5556 | 22.2222 |
| bharat-tiny-v3 | 88.8889 | 35.5556 | 22.2222 |
| falcon3-1b | 88.8889 | 35.5556 | 22.2222 |
| falcon3-3b | 88.8889 | 35.5556 | 22.2222 |
| gemma-4-e2b | 88.8889 | 35.5556 | 22.2222 |
| granite-3.3-2b | 88.8889 | 35.5556 | 22.2222 |
| granite-4.0-1b | 88.8889 | 35.5556 | 22.2222 |
| granite-4.0-h-1b | 88.8889 | 35.5556 | 22.2222 |
| granite-4.0-h-350m | 88.8889 | 35.5556 | 22.2222 |
| granite-4.0-h-micro | 88.8889 | 35.5556 | 22.2222 |
| granite-4.0-micro | 88.8889 | 35.5556 | 22.2222 |
| granite-4.2-3b | 88.8889 | 35.5556 | 22.2222 |
| minicpm5-1b | 88.8889 | 35.5556 | 22.2222 |
| ministral-3-3b | 88.8889 | 35.5556 | 22.2222 |
| navarasa-2b | 88.8889 | 35.5556 | 22.2222 |
| phi-3-mini | 88.8889 | 35.5556 | 22.2222 |
| phi-3.5-mini | 88.8889 | 35.5556 | 22.2222 |
| phi-4-mini | 88.8889 | 35.5556 | 22.2222 |
| qwen-0.5b | 88.8889 | 35.5556 | 22.2222 |
| qwen-1.5b | 88.8889 | 35.5556 | 22.2222 |
| qwen2.5-3b | 88.8889 | 35.5556 | 22.2222 |
| qwen2.5-coder-1.5b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-0.6b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-1.7b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-4b | 88.8889 | 35.5556 | 22.2222 |
| qwen3-8b-4bit | 88.8889 | 35.5556 | 22.2222 |
| qwen3-8b-lora | 88.8889 | 35.5556 | 22.2222 |
| qwen3.5-0.8b | 88.8889 | 35.5556 | 22.2222 |
| qwen3.5-2b | 88.8889 | 35.5556 | 22.2222 |
| sarvam-1 | 88.8889 | 35.5556 | 22.2222 |
| sarvam-2b-v0.5 | 88.8889 | 35.5556 | 22.2222 |
| smollm-1.7b | 88.8889 | 35.5556 | 22.2222 |
| smollm-360m | 88.8889 | 35.5556 | 22.2222 |
| smollm-local | 88.8889 | 35.5556 | 22.2222 |
| smollm3-3b | 88.8889 | 35.5556 | 22.2222 |
| tinyllama-1.1b | 88.8889 | 35.5556 | 22.2222 |

Language sample sizes on this held-out set: English 142, Hindi 60, Hinglish 98.
The machine-readable table is benchmark/results.csv.
