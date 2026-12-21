<!--
Saved copy of Cursor's unpublished benchmark draft, as the user pasted it into the research session on 21 December 2026.
It is kept unchanged so the case study can cite it. The raw files it names (benchmark/results.csv, benchmark/outputs/, benchmark/runs/,
benchmark/roster.yaml, benchmark/*.py) were not on any pushed branch when this copy was saved.
-->

# Public support-intent benchmark report

This is the combined unpublished draft for one task: the public synthetic support-intent set `Sachin-099/hinglish-support-intents-india`. The published test split is the held-out set, 300 rows. The baseline is `gemini-3.5-flash-lite` at quality 0.940. The held-out set, labels, and system prompt stayed unchanged.

Do not switch. No cheaper candidate passed the held-out comparison.

This report has not been published. A public practice set is not a decision about a real startup's traffic. SentiMix remains a later second task and is not scored here.

Facts, vendor claims, and opinion are in separate sections. Scores below come only from complete 300-row runs scored through Pord. A partial sample is not a score.

## Facts

### Pass rule

A candidate must stay within 2 percentage points of the baseline overall, on must-pass, and on each language with at least 20 held-out examples, and must cost less per 1,000 requests than the baseline. If any language is worse beyond tolerance, it does not pass. A partial quota sample is not a pass.

Language sample sizes on this held-out set: English 142, Hindi 60, Hinglish 98.

### Where each scored run happened

- Local CPU: keyword rules and the open models that finished all 300 rows on this machine.
- Colab Tesla T4: saved Qwen3-4B, Qwen3-8B 4-bit, and Qwen3-8B LoRA outputs. Those files were reused.
- Hosted by Gemini API: the baseline and the other hosted runs. A hosted open model is not a local run.

### Scored table

Self-hosted decision cost uses the default GPU table at utilisation 0.5. Hosted models use paid list prices even when the run itself was free. Gemma 4 has no paid list price on the Gemini pricing page, so its cost cannot be compared.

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

The machine-readable table is `benchmark/results.csv`.

### Pass or fail reasons

- gemini-3.5-flash-lite: baseline
- gemini-3.1-flash-lite: Licence is missing or unclear, so this candidate cannot be recommended for a commercial switch.
- gemma-4-26b-a4b-it: cost could not be compared
- gemma-4-31b-it: cost could not be compared
- qwen3-8b-lora: cost per 1,000 requests is not lower than the baseline
- keyword-rules: must-pass rate is worse than the baseline beyond tolerance; overall quality is worse than the baseline beyond tolerance; en quality is worse than the baseline beyond tolerance; hi quality is worse than the baseline beyond tolerance; hinglish quality is worse than the baseline beyond tolerance
- falcon3-1b, falcon3-3b, navarasa-2b: licence missing or unclear, and quality and cost failed
- qwen2.5-3b, sarvam-1, sarvam-2b-v0.5: licence restricts commercial use, and quality and cost failed
- Every other scored candidate: quality worse than the baseline beyond tolerance on must-pass, overall, and each language, and self-hosted cost not lower than the baseline

### When a local or open model matched or beat the baseline

Baseline, hosted by Gemini API:

- quality 0.940, must-pass 0.920
- English 0.963 on 142, Hindi 0.8875 on 60, Hinglish 0.9388 on 98
- cost INR 3.4215 per 1,000 requests, paid list price
- latency p50 747.49 ms

No scored candidate passed Pord's full recommendation.

Quality within tolerance:

- `gemini-3.1-flash-lite`, hosted by Gemini API, quality 0.945, must-pass 0.9267, English 0.963, Hindi 0.8875, Hinglish 0.9541, cost INR 2.6147 per 1,000 requests from the paid list price. Those numbers stay within 2 percentage points of the baseline and cost less. Pord still did not recommend it, because the licence string `Gemini API terms` is treated as unclear for a commercial switch. This is not a local run.
- `qwen3-8b-lora`, Colab Tesla T4, quality 0.9625, must-pass 0.950, English 0.963, Hindi 0.950, Hinglish 0.9694. This stayed within 2 percentage points of the baseline overall, on must-pass, and on each language. It failed because cost per 1,000 requests was not lower than the baseline. This is the only local-weight model that matched quality, and it needed LoRA.
- `gemma-4-26b-a4b-it`, hosted by Gemini API, quality 0.960, must-pass 0.9467, English 0.9736, Hindi 0.9375, Hinglish 0.9541. This stayed within tolerance on quality. It failed because cost could not be compared. This is a hosted open model, not a local run.
- `gemma-4-31b-it`, hosted by Gemini API, quality 0.965, must-pass 0.9533, English 0.9789, Hindi 0.9375, Hinglish 0.9617, latency p50 50687.45 ms. This stayed within tolerance on quality. It failed because cost could not be compared. This is a hosted open model, not a local run.

No scored model both stayed within the quality tolerance, cost less than the baseline, and passed the licence check.

Closest local CPU quality:

- `gemma-4-e2b` 0.8975
- `granite-4.0-h-micro` 0.860
- `qwen2.5-3b` 0.8325
- `granite-4.0-micro` 0.820
- `phi-4-mini` 0.8192

`qwen3-4b` on a Colab Tesla T4 remains 0.820. Every local or Colab run without LoRA was worse than the baseline beyond tolerance. Local CPU models did not match baseline quality.

LoRA:

- The Qwen3-8B base quality 0.8425 is within 10 points of the 0.940 baseline, so reusing the existing LoRA result was allowed.
- The adapter was trained on the public synthetic train labels. Held-out rows and frontier-model outputs were not used.
- LoRA raised quality from 0.8425 to 0.9625 on this held-out set. The adapter weights are not in the repository.
- No newly scored local CPU model reached the 10-point LoRA gate. The closest was `gemma-4-e2b` at 0.8975, which is 4.25 points below 0.940.

Language:

- Every untrained local or Colab model was worse than the baseline beyond tolerance on at least one language, and the closest local CPU models were worse on all three.
- `gemini-3.1-flash-lite` matched the baseline on English and Hindi and was higher on Hinglish.
- Hosted Gemma 4 26B A4B and hosted Gemma 4 31B were at or above the baseline on all three languages.

Licence:

- sarvam-1 and sarvam-2b-v0.5 use the Sarvam AI Research License. qwen2.5-3b uses the Qwen research licence. Commercial use is restricted.
- Falcon 3 and Navarasa 2B do not state a licence that Pord treats as clearly permissive.
- The scored Apache-2.0 and MIT models can be used commercially under those licences. That does not make them pass the quality or cost rule.

Cost and utilisation:

- Keyword rules cost INR 0, and failed quality on every language.
- Every self-hosted model used the default GPU table. At utilisation 0.5 the decision cost is INR 35.5556 per 1,000 requests. At utilisation 0.2 it is INR 88.8889. At utilisation 0.8 it is INR 22.2222.
- INR 22.2222 is still higher than the baseline INR 3.4215, so utilisation alone does not make a self-hosted run pass the cost check on this price table.
- No measured serving cost and no real GPU quote were recorded.

### Self-hosted cost by utilisation

These figures use the default GPU table: INR 80 per hour. They are not a measured serving cost and not a live GPU quote. Every self-hosted scored model has the same table cost: 88.8889 at utilisation 0.2, 35.5556 at 0.5, and 22.2222 at 0.8.

### Skips and why

The roster has 74 models. 42 complete 300-row runs were scored. 32 were not scored. A skipped model is not a score.

No GPU, and Colab or Kaggle need a browser sign-in. Notebook commands are prepared:

- `gemma-4-e4b`: No local GPU. Colab and Kaggle need Priyansh to sign in through a browser.
- `gemma-4-12b`: No local GPU. A 16 GB card may fit this model only in reduced precision. Not run.
- `qwen3.5-4b`: No local GPU and no browser sign-in. No other checkpoint was substituted.
- `qwen3.5-9b`: No local GPU and no browser sign-in. A 9B model on a 16 GB card likely needs reduced precision. No other checkpoint was substituted.

Missing key, and quota below 300 even with a key:

- `groq-gpt-oss-20b`, `groq-gpt-oss-120b`, `groq-qwen3.8-27b`: No GROQ_API_KEY is present, and 100 requests per day cannot score all 300 held-out rows.
- `openrouter-free`: No OPENROUTER_API_KEY is present, and the unpaid free quota of 50 requests per day cannot score all 300 held-out rows.

Quota below 300. Partial files were not scored:

- `gemini-helium`: Free quota is 20 requests per day, so it cannot score all 300 held-out rows. It is not added as a second frontier baseline.
- `gemini-3.8-flash`: Free quota is 20 requests per day, so it cannot score all 300 held-out rows.
- `gemini-3-flash-preview`: Free quota is 20 requests per day. A partial sample is not scored. 16 of 300 rows were saved.
- `gemini-3.6-flash`: Free quota is 20 requests per day. A partial sample is not scored. 4 of 300 rows were saved.
- `gemini-3.5-flash`: This id shares the gemini-3.6-flash free quota of 20 requests per day. A partial sample is not scored. 2 of 300 rows were saved.
- `gemini-3.7-flash`: This id shares the gemini-3.8-flash free quota of 20 requests per day.
- `gemini-2.5-flash`: This id shares the exhausted gemini-3.5-flash-lite free quota of 500 requests per day.
- `gemini-3.1-flash-lite-preview`: The preview shares the gemini-3.1-flash-lite quota. That quota was already used by the completed 300-row gemini-3.1-flash-lite run. A partial sample is not scored. 169 of 300 rows were saved.
- `gemini-4-helium`: This id shares the gemini-helium free quota of 20 requests per day.

Other hosted blockers:

- `gemini-4-hydrogen`: The model returned HTTP 503 high demand on this key. It was not confirmed free for all 300 held-out rows.
- `gemini-flash-latest`: Calls timed out before a 300-row run could be confirmed. gemini-flash-lite-latest separately aliases the exhausted gemini-3.5-flash-lite quota.
- `gemini-2.5-flash-lite`: Live HTTP 404: no longer available to new users. Google says to use gemini-3.5-flash-lite.
- `gemini-2.5-pro`: Live HTTP 404: no longer available to new users.
- `gemini-4-carbon`: Not available on the free tier. A live call returned a quota error before a 300-row run.
- `gemini-4-neon`: Not available on the free tier.
- `gemini-4-argon`: Live HTTP 404: no longer available to new users. Google says to use gemini-4-carbon.
- `gemini-omni-1.2-flash`: Free tier is not supported.

Gated download. No HF_TOKEN is present:

- `gemma-3-1b`: Gated download. Hugging Face returned GatedRepoError 401.
- `llama-3.2-1b`: Gated download. Hugging Face returned GatedRepoError 401.
- `gemma-3n-e2b`: Gated download. Hugging Face returned GatedRepoError 401.
- `airavata`: About 7B parameters, above the local CPU target, and the download is gated.

Licence:

- `lfm2.5-1.2b`: The licence file is LFM Open License v1.0, which is not a permissive licence.

Load failure:

- `bharat-tiny-v1`: The published repo is an MLX 4-bit checkpoint. Transformers 5.27.1 refused it with mismatched weight shapes. The publisher fp16 fused repo was scored separately as `bharat-tiny-v1-fused`.
- `minicpm4-0.5b`: The remote code imports `transformers.utils.import_utils.is_torch_fx_available`, which is missing in transformers 5.27.1. The checkpoint cannot load without that remote code.

### What is still missing

- GPU notebook runs that need a browser sign-in: Gemma 4 E4B, Gemma 4 12B, Qwen3.5-4B, Qwen3.5-9B.
- Gated downloads that need an HF_TOKEN and licence acceptance.
- Groq and OpenRouter keys. Those published free quotas still cannot cover 300 rows.
- Gemini models whose live free quota is below 300, including the partial preview and flash files.
- A paid list price for Gemma 4, so hosted Gemma cost cannot be compared.
- A real GPU quote or a measured serving cost.
- The SentiMix second task. Its baseline is unfinished, and 3,000 held-out tweets exceed most free daily quotas.
- A GitHub pull request. GitHub write failed, so no PR exists.

## Vendor claims

These are published or live provider statements used while building the roster. They are not scores.

- The Gemini pricing page lists Gemma 4 as free of charge on the free tier, and lists the paid tier as not available. Google does not publish the free request table. Live 429 bodies on this key supplied the daily limits recorded above.
- The flash-lite baseline uses the paid list price in `prices/default.yaml`: 0.30 USD input and 2.50 USD output per million tokens, at 92.23 INR per USD.
- `gemini-3.1-flash-lite` uses the paid list price on the same pricing page: 0.25 USD input and 1.50 USD output per million tokens.
- Groq's official rate-limit page lists 100 requests per day for `openai/gpt-oss-20b`, `openai/gpt-oss-120b`, and `qwen/qwen3.8-27b`.
- OpenRouter unpaid `:free` quota is 50 requests per day.
- Google's live 404 bodies said `gemini-2.5-flash-lite`, `gemini-2.5-pro`, and `gemini-4-argon` are no longer available to new users.

## Reproducibility

Same conditions:

- System prompt: the unchanged prompt in `benchmark/roster.yaml`.
- User message: the ticket text only.
- Temperature 0 or greedy decoding.
- Thinking disabled where the model has it. Hosted Gemma 4 runs used `reasoning_effort=minimal`.
- New runs use max output tokens 16. The saved flash-lite baseline used 64.
- Output parsing uses Pord's `extract_allowed_label`.

The public logs are gitignored. Fetch them before scoring:

```bash
python3 examples/hinglish-support/fetch.py
python3 -m pip install -e .
python3 benchmark/check_outputs.py
python3 benchmark/score.py
```

`benchmark/score.py` imports the public data, uses the published split, and calls `pord import-run` for every complete 300-row file. `benchmark/check_outputs.py` checks that every scored result file has all 300 held-out ids once, with `output` and `raw_output`, and no train or validation ids.

Local CPU rerun:

```bash
python3 -m pip install -r benchmark/requirements-cpu.txt
python3 benchmark/run_local.py --id bharat-tiny-v3 --model eulogik/Bharat-Tiny-LLM-v3 --revision 3ddd5094db76eb1926ea15804e84a079503f88e6
python3 benchmark/run_local.py --id ministral-3-3b --model mistralai/Ministral-3-3B-Instruct-2512 --revision d07744a1b69c36ce86636d90ac03c7ca710d40d4 --dtype bfloat16 --loader image-text
```

The local CPU versions used here were Python 3.12.3, torch 2.16.0+cpu, and transformers 5.27.1. Models at about 2B and above were loaded in bfloat16. Phi-3.5-mini was loaded with the native Transformers implementation because its remote code failed on this Transformers version. Saved CPU and baseline runs stored the parsed output only. In those JSONL files, `raw_output` repeats the saved output. New local runs save the decoded text before parsing.

Hosted rerun, with the key in the environment and not committed:

```bash
python3 benchmark/run_hosted.py --id gemma-4-26b-a4b-it --model gemma-4-26b-a4b-it --reasoning-effort minimal
python3 benchmark/run_hosted.py --id gemma-4-31b-it --model gemma-4-31b-it --reasoning-effort minimal --timeout-s 180
python3 benchmark/run_hosted.py --id gemini-3.1-flash-lite --model gemini-3.1-flash-lite --max-tokens 16
python3 benchmark/run_hosted.py --id gemini-3.5-flash-lite --model gemini-3.5-flash-lite --max-tokens 64
```

The runner resumes by skipping ids already in the output file. A file with fewer than 300 rows is not scored.

Groq and OpenRouter commands are prepared. Do not score those runs unless the quota covers all 300 rows.

GPU notebook: open `benchmark/colab_gpu.ipynb` on a Colab or Kaggle GPU after signing in. Bring the JSONL back as `benchmark/outputs/<id>.jsonl` and write `benchmark/runs/<id>.json` with hardware, provider, model revision, precision or quantisation, date, library versions, and whether the run was local or hosted. Reuse a saved complete output instead of regenerating it.

Never train on held-out rows or on frontier-model outputs. LoRA is allowed only on the train split with human labels, and only if the base model is within 10 points of the baseline and a GPU is available.

Do not commit API keys, secrets, raw SentiMix tweets, or partial quota files.

## Opinion

On this synthetic task, a cheaper hosted model matched the baseline on quality and paid-list cost. That model is `gemini-3.1-flash-lite`. It is not a local run, and Pord did not recommend a commercial switch because the Gemini API terms string is treated as an unclear licence.

A local or open-weight model matched frontier quality only after a larger Qwen3-8B model and a LoRA adapter trained on the public train labels. The wider local CPU set, including the Indian open models scored here, did not get close enough to pass.

Matching quality was not enough for the self-hosted runs. On the default GPU table, self-hosted serving stayed more expensive than the flash-lite paid list price, even at utilisation 0.8. A real GPU quote or a measured serving cost could change that cost comparison. This draft does not have either number.

These statements are about this dataset, this prompt, and these scored runs only.
