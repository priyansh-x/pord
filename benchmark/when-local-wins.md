# When a local or open model matched the frontier baseline

This note uses only the scored results in `benchmark/results.csv` for one task: the public synthetic support-intent set, 300 held-out rows, baseline `gemini-3.5-flash-lite` at quality 0.940. It does not generalise beyond this task and dataset. A public practice set is not a decision about a real startup's traffic.

Facts and interpretation are separated. Interpretation is marked as opinion.

## Facts from this run

Baseline, hosted by Gemini API:

- quality 0.940, must-pass 0.920
- English 0.963 on 142, Hindi 0.8875 on 60, Hinglish 0.9388 on 98
- cost INR 3.4215 per 1,000 requests, paid list price
- latency p50 747.49 ms

No scored candidate passed Pord's full recommendation.

Quality and cost, ignoring the licence check:

- `gemini-3.1-flash-lite`, hosted by Gemini API, quality 0.945, must-pass 0.9267, English 0.963, Hindi 0.8875, Hinglish 0.9541, cost INR 2.6147 per 1,000 requests from the paid list price. Those numbers stay within 2 percentage points of the baseline and cost less. Pord still did not recommend it, because the licence string `Gemini API terms` is treated as unclear for a commercial switch.
- `qwen3-8b-lora`, Colab Tesla T4, quality 0.9625, must-pass 0.950, English 0.963, Hindi 0.950, Hinglish 0.9694. This stayed within 2 percentage points of the baseline overall, on must-pass, and on each language. It failed because cost per 1,000 requests was not lower than the baseline.
- `gemma-4-26b-a4b-it`, hosted by Gemini API, quality 0.960, must-pass 0.9467, English 0.9736, Hindi 0.9375, Hinglish 0.9541. This also stayed within tolerance on quality. It failed because cost could not be compared. This is a hosted open model, not a local run.
- `gemma-4-31b-it`, hosted by Gemini API, quality 0.965, must-pass 0.9533, English 0.9789, Hindi 0.9375, Hinglish 0.9617, latency p50 50687.45 ms. This stayed within tolerance on quality. It failed because cost could not be compared. This is a hosted open model, not a local run.

Quality and cost together:

- No scored model both stayed within the quality tolerance, cost less than the baseline, and passed the licence check.
- Keyword rules cost INR 0, and failed quality on every language.
- Every self-hosted model used the default GPU table. At utilisation 0.5 the decision cost is INR 35.5556 per 1,000 requests. At utilisation 0.8 it is INR 22.2222. Both are higher than the baseline cost of INR 3.4215.
- No measured serving cost and no real GPU quote were recorded, so the default table remains the cost basis.

Closest local CPU quality on this held-out set:

- `gemma-4-e2b` 0.8975
- `granite-4.0-h-micro` 0.860
- `qwen2.5-3b` 0.8325
- `qwen3-4b` on a Colab Tesla T4 remains 0.820
- `granite-4.0-micro` 0.820
- `phi-4-mini` 0.8192

Every one of those local or Colab runs without LoRA was worse than the baseline beyond tolerance.

LoRA:

- The Qwen3-8B base quality 0.8425 is within 10 points of the 0.940 baseline, so reusing the existing LoRA result was allowed.
- The adapter was trained on the public synthetic train labels. Held-out rows and frontier-model outputs were not used.
- LoRA raised quality from 0.8425 to 0.9625 on this held-out set. The adapter weights are not in this repository.
- No newly scored local CPU model reached the 10-point LoRA gate. The closest was `gemma-4-e2b` at 0.8975, which is 4.25 points below 0.940.

Language:

- Every untrained local or Colab model was worse than the baseline beyond tolerance on at least one language, and the local CPU models above were worse on all three.
- `gemini-3.1-flash-lite` matched the baseline on English and Hindi and was higher on Hinglish.
- Hosted Gemma 4 26B A4B and hosted Gemma 4 31B were at or above the baseline on all three languages.

Licence:

- sarvam-1 and sarvam-2b-v0.5 use the Sarvam AI Research License. qwen2.5-3b uses the Qwen research licence. Commercial use is restricted.
- Falcon 3 and Navarasa 2B do not state a licence that Pord treats as clearly permissive.
- The scored Apache-2.0 and MIT models can be used commercially under those licences. That does not make them pass the quality or cost rule.

Utilisation:

- Raising default-table utilisation from 0.5 to 0.8 lowers self-hosted cost from INR 35.5556 to INR 22.2222 per 1,000 requests.
- INR 22.2222 is still higher than the baseline INR 3.4215, so utilisation alone does not make a self-hosted run pass the cost check on this price table.

Where the run happened:

- Local CPU models did not match baseline quality.
- The only local-weight model that matched quality was Qwen3-8B with LoRA on a Colab Tesla T4.
- Hosted Gemma 4 26B A4B, hosted Gemma 4 31B, and hosted Gemini 3.1 Flash-Lite matched quality. None of these is a local run.

## Opinion

On this synthetic task, a cheaper hosted model matched the baseline on quality and paid-list cost. That model is `gemini-3.1-flash-lite`. It is not a local run, and Pord did not recommend a commercial switch because the Gemini API terms string is treated as an unclear licence.

A local or open-weight model matched frontier quality only after a larger Qwen3-8B model and a LoRA adapter trained on the public train labels. The wider local CPU set, including the Indian open models scored here, did not get close enough to pass.

Matching quality was not enough for the self-hosted runs. On the default GPU table, self-hosted serving stayed more expensive than the flash-lite paid list price, even at utilisation 0.8. A real GPU quote or a measured serving cost could change that cost comparison. This draft does not have either number.

These statements are about this dataset, this prompt, and these scored runs only.
