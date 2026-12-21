# Voice-assistant intent in English and Hindi (MASSIVE): do not switch, GPU runs pending

**Scope:** Amazon's public MASSIVE dataset. This is a practice set, not a decision about any real startup's traffic. A startup's own export, prices and serving quote could give a different answer.

**Status:** draft. The CPU candidates and the Claude baselines are complete and scored. Eight GPU runs (Qwen3 4B and 8B, untrained and fine-tuned, with and without constrained output) are running on Google Colab and are not in this page yet. A pending run is not a score.

## 1. Verdict

**Do not switch** to either CPU candidate. **[Fact]** (`massive-hindi/results/reports/report.md`: "Do not switch. No cheaper candidate passed the held-out comparison."; `results/reports/recommendation.json`)

| System | Quality | English | Hindi | Failed on |
| --- | --- | --- | --- | --- |
| Baseline: Claude Haiku 5.5 + 10 retrieved examples | 0.879 | 0.885 | 0.873 | n/a |
| e5-small + logistic regression (CPU) | 0.848 | 0.858 | 0.838 | overall, must-pass, English, Hindi |
| Character n-gram + logistic regression (CPU) | 0.828 | 0.836 | 0.819 | overall, must-pass, English, Hindi |

Both CPU candidates are cheaper and much faster, and both are worse than the baseline by more than 2 points overall and in each language. Under Pord's rule that is a do-not-switch. (`report.md`)

**The baseline trap. [Fact]** Against the same Haiku model with no examples in its prompt (0.724), Pord said **"Switch to cpu-floor."** (`results/reports/report-untuned-haiku-baseline.md`). Ten retrieved examples raised Haiku by 15.5 points and reversed the verdict. **[Opinion]** A switch decision made against an untuned frontier prompt can be wrong in the direction that costs a startup quality. Tune the baseline first.

## 2. The task, and who runs it

- Classify one request to a voice assistant into exactly one of 60 intents, such as `alarm_set`, `play_music`, `datetime_convert`. **[Fact]** (`massive-hindi/eval.yaml`, `results/claude/claude-haiku-fewshot10.frozen.json`)
- Every English test request has a Hindi counterpart localised by people, so the two languages are compared on the same requests. **[Fact]** (`massive-hindi/prepare.py`, MASSIVE 1.1 dataset card)
- **[Opinion]** This is the routing step in any Hindi-and-English voice or chat assistant: smart speakers, banking and telecom IVR bots, in-app assistants. No customer of Pord runs this task today.

## 3. One example from the dataset

| Field | Value | Source |
| --- | --- | --- |
| Row | `hi-IN-50` (held-out test, Hindi) | `data/logs.jsonl` from `prepare.py` |
| Text | "olly मुझे जी. एम. टी. में समय बताओ" ("olly, tell me the time in GMT") | MASSIVE test split |
| Gold label | `datetime_convert` | MASSIVE test split |
| Haiku, no examples | `datetime_query` (wrong) | `results/claude/claude-haiku.jsonl` |
| Haiku + 10 examples | `datetime_convert` (right) | `results/claude/claude-haiku-fewshot10.jsonl` |
| e5-small + LR | `datetime_query` (wrong) | `results/e5-small-lr.jsonl` |
| Character n-gram + LR | `datetime_query` (wrong) | `results/cpu-floor.jsonl` |

Picked because only the tuned baseline got it right. It shows one case, not the overall result. The English translation is ours.

## 4. Dataset

| Item | Value | Source |
| --- | --- | --- |
| Name | MASSIVE 1.1 (Amazon), locales en-US and hi-IN | `prepare.py` |
| Licence | CC BY 4.0 | MASSIVE release |
| Labels | Human. MASSIVE was localised and labelled by people from the SLURP English set. | MASSIVE dataset card |
| Download check | MD5 `1d84200c8322aa30a2c5d2125869085d` | `prepare.py` |
| Split | Published split. Test is the held-out set. | `report.md` warnings |
| Leak filter | 525 train and dev rows that were near-duplicates of a later split were dropped (Pord's `assign_groups`, 0.9 Jaccard). Test rows were not touched. | `prepare.py`, `data/dropped.json` |
| Sizes after the filter | Train 22,557, dev 4,012, test 5,948 | `prepare.py` output |
| Held-out per language | English 2,974, Hindi 2,974 | `report.md` |

## 5. Where each model ran

| System | Where it ran | Who ran it | Source |
| --- | --- | --- | --- |
| Character n-gram + LR | CPU, 4 cores, inside this research session's cloud container (Linux 6.18) | Claude Code research session | `results/floor-summary.json` |
| e5-small + LR | Same CPU container | Claude Code research session | `results/e5-small-lr-summary.json` |
| Claude Haiku 5.5, with and without examples | Hosted by Anthropic, called through headless Claude Code (`claude -p`) on the user's Claude plan. Not the raw API. | Claude Code research session | `results/claude/*.frozen.json` |
| Qwen3 4B and 8B, 8 runs | Google Colab GPU, pending | User's Colab helper | `lab/COLAB-RUNBOOK.md` |

## 6. Method

- **Pre-registration.** Every Claude run wrote a frozen file with the prompt, the model and the row count before its first call (`results/claude/*.frozen.json`). The CPU models chose their settings on dev and scored the test set once.
- **Prompt.** One system prompt listing all 60 labels: "Classify the user's request to a voice assistant. Reply with exactly one of these intent labels and nothing else: ..." (`claude-haiku.frozen.json`)
- **Baseline tuning, on dev only.** The tuned baseline adds the 10 most similar training requests, found with multilingual-e5-small, as solved examples. On 200 dev rows, 0 examples scored 0.72 English and 0.75 Hindi; 10 examples scored 0.91 and 0.92. K=10 was frozen before any test call. (`results/claude/claude-haiku-fewshot0-dev.jsonl`, `claude-haiku-fewshot10-dev.jsonl`, `claude-haiku-fewshot10.frozen.json` at 06:16:30Z, after the dev runs at 06:13 and 06:14)
- **CPU candidates.** Character 1 to 5 gram TF-IDF with logistic regression, one model per language, C chosen on dev (English 10, Hindi 3) (`floor-summary.json`). multilingual-e5-small embeddings with one logistic regression for both languages, C chosen on dev (`e5-small-lr-summary.json`, `lab/massive_embed.py`).
- **Scoring.** Exact label match, must-pass, weight 1, so quality equals accuracy (`eval.yaml`).
- **Pass rule.** Tolerance 0.02, at least 20 per language. Within tolerance overall, on must-pass, on English and on Hindi, and cheaper per 1,000 requests. `eval.yaml` sets no latency limit. (`eval.yaml`, `docs/decisions.md` D6)

## 7. Full results

All on 5,948 held-out rows, scored by Pord.

| System | Ran on | Quality (95% interval) | English | Hindi | INR / 1k | Latency p50 | Invalid outputs | Passed | Source |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Haiku 5.5 + 10 examples (baseline) | Hosted, Anthropic | 0.879 (0.871 to 0.888) | 0.885 | 0.873 | 18.4321 | 479 ms | 26 | baseline | `report.md` |
| e5-small + LR | CPU | 0.848 (0.837 to 0.857) | 0.858 | 0.838 | 0.0 | 12.3 ms | 0 | No | `report.md` |
| Character n-gram + LR | CPU | 0.828 (0.818 to 0.838) | 0.836 | 0.819 | 0.0 | 0.49 to 0.61 ms, measured outside Pord | 0 | No | `report.md`, `floor-summary.json` |
| Haiku 5.5, no examples (archived baseline) | Hosted, Anthropic | 0.724 (0.712 to 0.736) | 0.704 | 0.744 | 17.9842 | 830 ms | 135 | not a candidate | `report-untuned-haiku-baseline.md` |
| Qwen3 GPU runs (8) | Colab | pending | | | | | | | |

Paired quality difference against the baseline: e5-small + LR -0.031 (-0.041 to -0.022), character n-gram -0.051 (-0.061 to -0.042). Neither interval reaches zero. (`report.md`)

Invalid outputs are replies that were not one of the 60 labels, counted from the jsonl files.

## 8. Cost basis

- **Haiku: Pord's price table.** USD 0.10 input and USD 0.50 output per million tokens, added to the project's `prices.yaml` from Anthropic's published list. Pord multiplies the average token counts by those prices. **[Vendor claim]** for the price.
- **Claude Code overhead.** Claude Code adds its own setup text to every call, so the tuned baseline averaged 1,878 input tokens a request, much more than the prompt alone. A startup calling the API directly would send fewer tokens. Claude Code also billed these tokens as cache writes, at twice the input price, and reported USD 0.3855 per 1,000 requests at list price. Pord's table does not know about cache writes. (`results/claude/claude-haiku-fewshot10.jsonl`, `cost_usd_list` field)
- **[Opinion]** Both errors push the baseline cost up, which favours the cheaper candidates. The CPU candidates still fail on quality, so the verdict does not depend on the cost basis.
- **CPU candidates: INR 0.** Pord has no price for a CPU model, so it prices them at zero. A real server costs money. This page has no CPU quote.

## 9. Limits

- A public practice set, not real traffic. Short voice commands, not chat or support messages.
- Hindi only in Devanagari. No Hinglish, and no other Indian languages.
- The Claude calls went through Claude Code on a personal plan, not the raw API, so latency and token counts include Claude Code's overhead.
- Haiku is the baseline. Stronger frontier models were not run.
- The retrieval examples come from the training set. A startup needs its own labelled history to do the same.
- GPU runs are not in yet. They are the candidates most likely to come close.

## 10. What Cursor's support-intent benchmark adds

Cursor scored 42 systems on a different public task: 10-way support-ticket intent in English, Hindi and Hinglish, 300 held-out rows, Gemini baseline (`support-intent.md`, `sources/cursor-support-intent-benchmark-2026-12-21.md`). Those numbers are not comparable to this page: different data, labels, baseline and size. The patterns are worth setting side by side.

| Question | Support intent (Cursor) | MASSIVE (this page) |
| --- | --- | --- |
| Verdict | Do not switch | Do not switch |
| Best untrained cheap model | Gemma 4 E2B on CPU, 0.8975 vs 0.940 | e5-small + LR on CPU, 0.848 vs 0.879 |
| Does fine-tuning close the gap? | Yes: Qwen3-8B + LoRA 0.9625, then failed on cost | Pending Colab runs |
| Does Hindi fall furthest? | Yes, for most local models | Slightly: Hindi below English for every CPU model |
| What decided the verdict | Quality for most models; cost for LoRA; licence and missing price for the hosted near-misses | Quality |
| Indian open models | sarvam-1 0.44, Bharat-Tiny 0.05 or less, Navarasa 0.06 | Not run here |

**[Opinion]** Across both tasks, no small model off the shelf replaced the frontier model, and the one that matched it needed fine-tuning and a GPU. Cursor's result also shows that once quality matches, cost becomes the deciding check, and Pord's default GPU table makes self-hosting look expensive. A measured serving cost is the missing number in both studies.

## Sources

- `massive-hindi/results/reports/report.md`, `recommendation.json`, `report-untuned-haiku-baseline.md`
- `massive-hindi/results/floor-summary.json`, `e5-small-lr-summary.json`, `cpu-floor.jsonl`, `e5-small-lr.jsonl`
- `massive-hindi/results/claude/*.jsonl`, `*.frozen.json`, `baseline-haiku*.yaml`
- `massive-hindi/prepare.py`, `eval.yaml`, `lab/massive_floor.py`, `lab/massive_embed.py`, `lab/claude_fewshot.py`, `lab/COLAB-RUNBOOK.md`
- `support-intent.md`, `sources/cursor-support-intent-benchmark-2026-12-21.md`
- `docs/decisions.md`
