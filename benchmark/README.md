# Public benchmark draft

This folder is a reproducible draft of one public benchmark. It has not been published.

The task is the public synthetic support-intent set `Sachin-099/hinglish-support-intents-india`, stored under `examples/hinglish-support`. The published test split is the held-out set: 300 rows. The baseline is `gemini-3.5-flash-lite` at quality 0.940. The held-out set, labels, and system prompt stay unchanged.

`examples/sentimix-hinglish` is a second task for later. Its baseline is unfinished, and 3,000 held-out tweets exceed most free daily quotas. Raw SentiMix tweets are not in this folder.

A public practice set is not a decision about a real startup's traffic.

## Pass rule

Pord's existing pass rule is unchanged. A candidate must stay within 2 percentage points of the baseline overall, on must-pass, and on each language with at least 20 held-out examples, and must cost less per 1,000 requests than the baseline. If any language is worse beyond tolerance, it does not pass. A partial sample caused by a quota is not a pass.

## Where each run happened

- Local CPU: rules and the open models under about 4B that finished all 300 rows on this machine.
- Colab Tesla T4: saved Qwen3-4B, Qwen3-8B 4-bit, and Qwen3-8B LoRA outputs. Those files were reused. They were not regenerated here.
- Hosted by a provider: Gemini API runs. A hosted open model is not a local run.

Colab and Kaggle GPU runs need a browser sign-in. Hosted APIs need `GEMINI_API_KEY`, `GROQ_API_KEY`, or `OPENROUTER_API_KEY`. Do not commit those keys.

## Same conditions

- System prompt: the unchanged prompt in `benchmark/roster.yaml`.
- User message: the ticket text only.
- Temperature 0 or greedy decoding.
- Thinking disabled where the model has it. Hosted Gemma 4 runs used `reasoning_effort=minimal`.
- New runs use max output tokens 16. The saved flash-lite baseline used 64.
- Output parsing uses Pord's `extract_allowed_label`.

## Refetch the data

The public logs are gitignored. Fetch them before scoring:

```bash
python3 examples/hinglish-support/fetch.py
```

## Score saved outputs

Install Pord, then rebuild the tables from the checked-in JSONL files:

```bash
python3 -m pip install -e .
python3 benchmark/check_outputs.py
python3 benchmark/score.py
```

`benchmark/score.py` imports the public data, uses the published split, and calls `pord import-run` for every complete 300-row file. It then writes `benchmark/results.csv` and `benchmark/results.md`.

`benchmark/check_outputs.py` checks that every scored result file has all 300 held-out ids once, with `output` and `raw_output`, and no train or validation ids. A roster row marked `incomplete_not_scored` is skipped until it has 300 rows.

The wider free roster is in `benchmark/roster.yaml`. A skipped row records the blocker: missing key, quota below 300, no GPU, gated download, licence, or a load failure. Partial quota files are not scored.

## Rerun a local CPU model

```bash
python3 -m pip install -r benchmark/requirements-cpu.txt
python3 benchmark/run_local.py --id bharat-tiny-v3 --model eulogik/Bharat-Tiny-LLM-v3 --revision 3ddd5094db76eb1926ea15804e84a079503f88e6
python3 benchmark/run_local.py --id ministral-3-3b --model mistralai/Ministral-3-3B-Instruct-2512 --revision d07744a1b69c36ce86636d90ac03c7ca710d40d4 --dtype bfloat16 --loader image-text
```

Use the model id and revision from `benchmark/roster.yaml`. The local CPU versions used here were Python 3.12.3, torch 2.16.0+cpu, and transformers 5.27.1. Models at about 2B and above were loaded in bfloat16. Phi-3.5-mini was loaded with the native Transformers implementation because its remote code failed on this Transformers version.

Saved CPU and baseline runs stored the parsed output only. In those JSONL files, `raw_output` repeats the saved output. New local runs save the decoded text before parsing.

## Rerun a hosted model

```bash
export GEMINI_API_KEY=...
python3 benchmark/run_hosted.py --id gemma-4-26b-a4b-it --model gemma-4-26b-a4b-it --reasoning-effort minimal
python3 benchmark/run_hosted.py --id gemma-4-31b-it --model gemma-4-31b-it --reasoning-effort minimal --timeout-s 180
python3 benchmark/run_hosted.py --id gemini-3.1-flash-lite --model gemini-3.1-flash-lite --max-tokens 16
python3 benchmark/run_hosted.py --id gemini-3.5-flash-lite --model gemini-3.5-flash-lite --max-tokens 64
```

The runner resumes by skipping ids already in the output file. A file with fewer than 300 rows is not scored.

Groq and OpenRouter commands are prepared, but those runs were skipped:

```bash
python3 benchmark/run_hosted.py --id groq-gpt-oss-20b --model openai/gpt-oss-20b --base-url https://api.groq.com/openai/v1 --api-key-env GROQ_API_KEY
python3 benchmark/run_hosted.py --id openrouter-free --model <model-id>:free --base-url https://openrouter.ai/api/v1 --api-key-env OPENROUTER_API_KEY
```

Do not score a Groq or unpaid OpenRouter run unless the quota covers all 300 rows.

## Rerun a GPU notebook model

Open `benchmark/colab_gpu.ipynb` on a Colab or Kaggle GPU after signing in. Copy `examples/hinglish-support/data/logs.jsonl` and `benchmark/gpu_run.py` into the notebook. Example:

```bash
python gpu_run.py --logs logs.jsonl --model Qwen/Qwen3-4B --revision 1cfa9a7208912126459214e8b04321603b3df60c --out qwen3-4b.jsonl
python gpu_run.py --logs logs.jsonl --model Qwen/Qwen3-8B --revision b968826d9c46dd6066d109eabc6255188de91218 --load-in-4bit --out qwen3-8b-4bit.jsonl
python gpu_run.py --logs logs.jsonl --model google/gemma-4-E4B-it --revision 4ecc2ba63bcac23ba4a767fc87025b1450f84c9c --out gemma-4-e4b.jsonl
python gpu_run.py --logs logs.jsonl --model Qwen/Qwen3.5-4B --revision 851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a --out qwen3.5-4b.jsonl
python gpu_run.py --logs logs.jsonl --model Qwen/Qwen3.5-9B --revision c202236235762e1c871ad0ccb60c8ee5ba337b9a --load-in-4bit --out qwen3.5-9b.jsonl
```

Bring the JSONL back as `benchmark/outputs/<id>.jsonl` and write `benchmark/runs/<id>.json` with hardware, provider, model revision, precision or quantisation, date, library versions, and whether the run was local or hosted. Then rerun the checker and `benchmark/score.py`.

Reuse a saved complete output instead of regenerating it.

## LoRA

Never train on held-out rows or on frontier-model outputs. LoRA is allowed only on the train split with human labels, and only if the base model is within 10 points of the baseline and a GPU is available. The reused Qwen3-8B LoRA result meets that quality gate: base quality 0.8425 versus baseline 0.940. The adapter weights are not in this repository.

## Cost

Hosted models use paid list prices even if the run was free. The flash-lite baseline uses the paid list price in `prices/default.yaml`: 0.30 USD input and 2.50 USD output per million tokens, at 92.23 INR per USD.

Self-hosted models use the default GPU table unless a measured serving cost or a real GPU quote exists. This draft uses the default table: INR 80 per hour. At utilisation 0.2, 0.5, and 0.8 the table cost is INR 88.8889, 35.5556, and 22.2222 per 1,000 requests. No measured serving cost and no real GPU quote were recorded.

Gemma 4 is free of charge on the Gemini free tier, and the pricing page lists the paid tier as not available. No Gemma cost was invented, so cost cannot be compared.

`gemini-3.1-flash-lite` uses the paid list price on the same pricing page: 0.25 USD input and 1.50 USD output per million tokens.

## Files

- `benchmark/roster.yaml`: model roster
- `benchmark/outputs/`: per-example JSONL
- `benchmark/runs/`: run metadata
- `benchmark/results.csv` and `benchmark/results.md`: scored tables
- `benchmark/when-local-wins.md`: reading of these results only
- `benchmark/benchmark-report.md`: combined unpublished report
