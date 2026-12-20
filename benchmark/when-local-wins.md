# When a local or open model matched the frontier baseline

This note uses only the scored results in `benchmark/results.csv` for one task: the public synthetic support-intent set, 300 held-out rows, baseline `gemini-3.5-flash-lite` at quality 0.940. It does not generalise beyond this task and dataset. A public practice set is not a decision about a real startup's traffic.

Facts and interpretation are separated. Interpretation is marked as opinion.

## Facts from this run

Baseline, hosted by Gemini API:

- quality 0.940, must-pass 0.920
- English 0.963 on 142, Hindi 0.8875 on 60, Hinglish 0.9388 on 98
- cost INR 3.4215 per 1,000 requests, paid list price
- latency p50 747.49 ms

No scored candidate passed the full rule.

Quality, ignoring cost:

- `qwen3-8b-lora`, Colab Tesla T4, quality 0.9625, must-pass 0.950, English 0.963, Hindi 0.950, Hinglish 0.9694. This stayed within 2 percentage points of the baseline overall, on must-pass, and on each language. It failed only because cost per 1,000 requests was not lower than the baseline.
- `gemma-4-26b-a4b-it`, hosted by Gemini API, quality 0.960, must-pass 0.9467, English 0.9736, Hindi 0.9375, Hinglish 0.9541. This also stayed within tolerance on quality. It failed because cost could not be compared. This is a hosted open model, not a local run.

Quality and cost together:

- No scored model both stayed within the quality tolerance and cost less than the baseline.
- Keyword rules cost INR 0, and failed quality on every language.
- Every self-hosted model used the default GPU table. At utilisation 0.5 the decision cost is INR 35.5556 per 1,000 requests. At utilisation 0.8 it is INR 22.2222. Both are higher than the baseline cost of INR 3.4215.
- No measured serving cost and no real GPU quote were recorded, so the default table remains the cost basis.

Model size, on the scored runs:

- Local CPU: SmolLM2-135M 0.0167, Bharat-Tiny-LLM-v2 0.0217, Bharat-Tiny-LLM-v3 0.0525, sarvam-1 0.4408, Qwen2.5-0.5B 0.5275, Qwen2.5-1.5B 0.7683.
- Colab Tesla T4, no LoRA: Qwen3-4B 0.820, Qwen3-8B 4-bit 0.8425.
- Colab Tesla T4, LoRA: Qwen3-8B 0.9625.
- Hosted Gemma 4 26B A4B: 0.960.

LoRA:

- The Qwen3-8B base quality 0.8425 is within 10 points of the 0.940 baseline, so reusing the existing LoRA result was allowed.
- The adapter was trained on the public synthetic train labels. Held-out rows and frontier-model outputs were not used.
- LoRA raised quality from 0.8425 to 0.9625 on this held-out set. The adapter weights are not in this repository.

Language:

- Every untrained local or Colab model was worse than the baseline beyond tolerance on English, Hindi, and Hinglish.
- Hindi was the weakest language for keyword rules (0.3625), Qwen2.5-0.5B (0.3875), and Qwen2.5-1.5B (0.600).
- Qwen3-8B LoRA was at or above the baseline on all three languages.
- Hosted Gemma 4 26B A4B was at or above the baseline on all three languages.

Licence:

- sarvam-1 uses the Sarvam AI Research License. Commercial use is restricted, so it cannot be recommended for a commercial switch even before the quality and cost checks.
- The scored Apache-2.0 models can be used commercially under that licence. That does not make them pass the quality or cost rule.
- Qwen2.5-3B-Instruct was not run because its licence is a research licence.

Utilisation:

- Raising default-table utilisation from 0.5 to 0.8 lowers self-hosted cost from INR 35.5556 to INR 22.2222 per 1,000 requests.
- INR 22.2222 is still higher than the baseline INR 3.4215, so utilisation alone does not make the LoRA run pass the cost check on this price table.

Where the run happened:

- Local CPU models did not match baseline quality.
- The only local-weight model that matched quality was Qwen3-8B with LoRA on a Colab Tesla T4.
- Hosted Gemma 4 26B A4B matched quality and is not a local run.

## Opinion

On this synthetic task, a local or open model matched frontier quality only after a larger Qwen3-8B model and a LoRA adapter trained on the public train labels. Smaller local CPU models, including the Indian open models scored here, did not get close.

Matching quality was not enough to pass. On the default GPU table, self-hosted serving stayed more expensive than the flash-lite paid list price, even at utilisation 0.8. A real GPU quote or a measured serving cost could change that cost comparison. This draft does not have either number.

A hosted open model can match quality without being a local run. Gemma 4 26B A4B did that here, and its cost still cannot be compared because no paid list price is published.

These statements are about this dataset, this prompt, and these scored runs only.
