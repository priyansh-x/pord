# Pord research program: from one weak case study to a body of evidence

Draft 1, 21 December 2026. Proposal only. Nothing in it has been run.

Labels: **[Fact]** is something in a cited source or a saved file. **[Vendor claim]** is a company's statement about its own results. **[Opinion]** is a judgement.

---

## 1. What Interlock actually does

Sources, both read directly on 21 December 2026: [structured extraction](https://getinterlock.ai/case-studies/structured-extraction.html) and [prior authorization](https://getinterlock.ai/case-studies/prior-authorization.html).

### 1.1 The structure of each page

| Section | Structured extraction | Prior authorization | What it does for the reader |
| --- | --- | --- | --- |
| Headline | "21% more accurate than Claude Opus 5.5 ... at up to 164× lower cost" | "passes 72% of prior-authorization tasks ... at 27× lower cost" | Quality, cost and a named frontier rival in one line |
| TL;DR | three numbers: accuracy, cost, speed | same three | The whole result in ten seconds |
| Chart | top 3 systems on quality and cost | same | Makes the gap visible |
| Where this shows up | voice agents, support, sales, intake | hospitals, clinics, revenue cycle, health AI | Tells a buyer "this is your task" |
| Real example | one conversation and its exact record | none | Makes the task concrete |
| What was built | a small model plus a rule layer | code for routine steps, open models for judgement, checks | The product is a system, not a model |
| Methodology | 4 numbered parts | 4 numbered parts | Earns trust |
| Full table | 12 systems | 6 systems | Nothing hidden, losers included |

### 1.2 Why it persuades

1. **Public benchmarks with their own graders. [Fact]** Schema-Guided Dialogue with "the benchmark's official evaluator"; Stanford's HealthAdminBench with "the benchmark's own grader". Nobody can say the test was rigged by choosing the data.
2. **Strong, tuned baselines. [Fact]** "Each commercial model was tuned before testing, as a strong in-house team would tune it", including retrieved solved examples. The headline compares against the *best* version of the frontier model, not a bare prompt.
3. **A system, not a model. [Fact]** "Specialized AI model ... paired with rules that are applied exactly, every time." The table shows the model alone too (56.0% against 68.4% for the full system), so the reader sees what the rules add.
4. **A strict metric that matches business value. [Fact]** "every detail right" for a whole conversation, and "A task passes only if every check passes".
5. **Pre-registration. [Fact]** "Each model's configuration was frozen before its single test run, and every change to the protocol ... is recorded with a timestamp."
6. **Statistics. [Fact]** "95% confidence intervals from a cluster bootstrap that resamples whole conversations", cross-checked with a permutation test and repeated on MultiWOZ 2.4.
7. **Cost from a real bill, stated by basis. [Fact]** "the GPU bill for the run divided by 60 tasks", and an estimate at "one GPU, busy 30% of the time", against list prices.
8. **Training cost shown. [Fact]** "2 hours 25 minutes and $9.55 of computing".

### 1.3 Where it is weak

These are **[Opinion]** except where quoted.

- The prior-authorization headline (72% against 68%) is about 2 tasks out of 60, and the page itself says "a gap of a few points is within run-to-run variation".
- The GPU type, hourly price and base model are not named. "The full protocol is available on request" rather than published. The pipeline is proprietary.
- Only English. No per-segment or per-language breakdown.
- Every result is a win. There is no example of "we tried, and the frontier model should stay".

### 1.4 What Pord's current case study gets wrong by comparison

This is a frank assessment of `support-intent.md`. **[Opinion]**, with facts cited.

| Interlock does | Pord's support-intent page does |
| --- | --- |
| A public benchmark with human labels | A synthetic set whose labels were written by `gpt-5.6-luna` (dataset `generator` field) |
| Tuned frontier baselines, the best ones | An untuned one-line prompt on a free-tier flash-lite stand-in |
| A system: model plus rules | Bare models only |
| Cost from a real GPU bill or a stated estimate | A default price table; latency not recorded on the GPU runs |
| Speed for every system | Blank for the three best candidates |
| Pre-registered, frozen configs | No record of when configs were fixed |
| One clear story | A verdict decided by a price-table artifact |

The verdict ("do not switch") may well be right, but the page cannot show *why* with any force. The fix is not better writing. It is better experiments.

---

## 2. What Pord can prove that Interlock does not

**[Opinion]** These are the angles where Pord can lead, not follow.

1. **Indian languages, per-language parity.** Interlock reports one number. Pord reports English, Hindi and Hinglish separately and fails a candidate on any one. For an Indian buyer, "it works in Hindi too" is the question.
2. **Everything published.** Prompts, configs, predictions, grader and price inputs, all in the repo. Interlock's protocol is "on request". Pord's can be one `git clone` away. That is the trust edge for an open, local-first tool.
3. **Honest verdicts.** Pord publishes "do not switch" when that is the answer. Over a dozen case studies, a mix of switches and refusals is more believable than a wall of wins.
4. **Cost in rupees at measured throughput.** Measured serving cost on a named GPU at a stated INR hourly price, with the utilisation curve, against frontier list prices at the day's USD/INR rate.
5. **Ownership.** Every winning candidate ships as a bundle the reader can download and run.

---

## 3. The research standard for every Pord case study

Every experiment follows this protocol. Items marked *(product)* need a change in `src/`; those are suggestions for Cursor, not made here.

1. **Data:** public, human-labelled, licence recorded. Model-written labels are allowed only with a human-agreement check (D9). Synthetic sets are practice runs, never headline case studies.
2. **Split:** the published test split is held out and touched once. Prompt tuning and technique screening use the dev split only.
3. **Pre-registration:** before the test run, write `protocol.yaml` with the candidate configs, eval suite, and the date, and record its hash. *(product: `pord freeze`)*
4. **Baselines, tuned:** the frontier baseline gets prompt variants, few-shot retrieval from the training split, and output-format options, compared on dev. The best is frozen. The untuned version is also reported.
5. **Candidate ladder, cheapest first:**
   1. cheaper hosted model, tuned the same way
   2. open model, zero-shot
   3. open model plus a deterministic layer (constrained decoding to allowed labels or schema, post-rules) *(product: constrained-output candidate type)*
   4. open model with LoRA on the training split
   5. LoRA plus the deterministic layer
   Each rung reports alone, so the reader sees what each step adds.
6. **Metrics:** the benchmark's official metric, plus a strict "every detail right" metric where one fits, plus Pord's must-pass rate.
7. **Statistics:** 95% intervals; cluster bootstrap where examples group (a conversation, a scenario); paired differences against the baseline. *(product: cluster bootstrap)*
8. **Languages:** per-language results; at least 20 held-out examples per language, or the language is reported as insufficient.
9. **Cost:** frontier at list prices on the run date. Open models at **measured** batched throughput on a named GPU at a stated INR hourly price, plus the 0.2/0.5/0.8 utilisation curve. Training cost reported. *(product: measured batched throughput in `import-run`)*
10. **Latency:** measured per request, p50 and p95, with the concurrency stated.
11. **Publish:** predictions, configs, protocol and report in `case-studies/<id>/`.
12. **Verdict:** Pord's pass rule unchanged. A do-not-switch is published with the same care.

---

## 4. The experiment slate

Status column: **verified** means the licence and access were checked on 21 December 2026 from the source named. **to verify** means not yet checked; it must be checked before running.

| # | Task | Dataset | Licence | Languages | Where it shows up [Opinion] | Status |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | Intent classification, 60 intents | MASSIVE 1.1 (Amazon), human-localised from SLURP | CC BY 4.0, per [NOTICE.md](https://github.com/alexa/massive/blob/main/NOTICE.md); download on Amazon S3 (40 MB) | en-US, hi-IN (parallel) | voice assistants, support routing, app commands | verified |
| E2 | Slot extraction, full frame right | MASSIVE 1.1 slots, 55 slot types | CC BY 4.0 | en-US, hi-IN | booking and intake bots; the Indian-language twin of Interlock's extraction study | verified |
| E3 | Code-mixed sentiment | SemEval-2020 Task 9 SentiMix | CC BY 4.0 (`examples/sentimix-hinglish/ATTRIBUTION.md`) | Hinglish (real tweets) | social listening, review triage, support tone | already set up; baseline pending |
| E4 | Hinglish-to-Devanagari transliteration | ai4bharat/Aksharantar | metadata says only "cc"; exact variant to verify on the card | Hindi romanised to native script | search, voice text normalisation, chat input | to verify |
| E5 | Hindi sentence summarisation | ai4bharat/IndicSentenceSummarization (IndicNLG) | CC BY-NC 4.0 (datasets-server info) | hi | headline and notification writing | verified; non-commercial, so a research result only, never a commercial switch |
| E6 | Hindi named entity extraction | ai4bharat/Naamapadam | CC0 1.0 (Hugging Face metadata) | hi | KYC, document intake | verified |
| E7 | Hindi extractive QA | ai4bharat/IndicQA | CC BY 4.0 (Hugging Face metadata) | hi | support knowledge bots | verified |
| E8 | Support intent (redo) | Sachin-099/hinglish-support-intents-india | CC BY 4.0 | en, hi, Hinglish | support routing | redo only after a human check of at least 20 labels per D9; until then a practice set |

**Gap [Fact]:** none of the verified sets has Hinglish except SentiMix. MASSIVE has hi-IN in Devanagari, not romanised Hinglish. Making Hinglish by transliterating MASSIVE would be synthetic and must be labelled so.

### 4.1 Recommended first study: E1 + E2, "MASSIVE Hindi"

**[Opinion]** Start here, because:
- Human-localised, CC BY 4.0, parallel English and Hindi, so per-language parity is a clean comparison of the *same* utterances.
- E2 is directly comparable to Interlock's strongest case study ("every detail right" on a structured record), in a language Interlock does not cover.
- Classification and slot filling have exact graders. No model judge needed.
- The test split is large enough for tight intervals. (Exact per-locale counts to be read from the download before pre-registration.)

Candidate slate for E1/E2:

| Rung | System | Where it runs |
| --- | --- | --- |
| Baseline | Frontier model, tuned prompt plus retrieved few-shot | hosted |
| Baseline, untuned | same, one-line prompt | hosted |
| 1 | Cheaper hosted model, tuned | hosted |
| 2 | Qwen3-4B / Qwen3-8B / an Indian open model, zero-shot | GPU |
| 3 | rung 2 plus constrained decoding to the 60 intents / slot schema | GPU |
| 4 | Qwen3-4B and Qwen3-8B with LoRA on the MASSIVE train split | GPU |
| 5 | rung 4 plus constrained decoding | GPU |
| Floor | Logistic regression on character n-grams | local CPU |

The CPU floor is cheap, shows how hard the task is, and is often embarrassingly strong on intent tasks. **[Opinion]**

### 4.2 Later studies

- E3 SentiMix: finish the baseline, add rungs 3 to 5.
- E5 summarisation: needs a model judge or ROUGE; report both and say which one decides.
- E6, E7: licences verified on 21 December 2026 from Hugging Face metadata. Both use loading scripts, so data must come from the repository files, not the datasets server.
- E4: after the exact licence is confirmed.

---

## 5. What this needs

### 5.1 Compute [Fact about this session]

This session's container has 4 CPU cores, 15 GB RAM and no GPU. It can run data preparation, the CPU floor, graders, statistics and writing. It cannot train or serve Qwen3 at useful speed. The earlier GPU runs used a Google Colab Tesla T4 (`examples/hinglish-support/results/gpu/manifest.json`), run outside this session.

Options, for the project owner to choose:
1. **Colab T4, run by the owner.** I write the notebooks; you run them and commit the outputs. Free or cheap. Slow, and T4 throughput is not a production serving number.
2. **A rented GPU (for example an L4 or A10 class card) for a few hours.** Gives real batched throughput for the cost line. Costs money, and needs your account.
3. **A hosted open-model API in India** (for example Sarvam Token Factory, E2E Blaze, per docs/01). Gives a real per-token price for open models without serving them. Costs money; the text leaves the machine.

### 5.2 Frontier baselines

A tuned frontier baseline is the core of a credible case study (section 1.2, point 2). The rule for this work so far was "do not run paid models". Free tiers cap at 500 requests a day for flash-lite (`examples/sentimix-hinglish/ATTRIBUTION.md`). A MASSIVE en+hi test run plus dev-split tuning needs several thousand calls per model. That needs either paid API access, or a free-tier run spread over many days.

### 5.3 Product support (suggestions for Cursor)

1. Constrained-output candidate type (allowed labels, JSON schema).
2. Measured batched throughput and per-request latency in `import-run`.
3. `pord freeze` to hash a protocol before the test run.
4. Cluster bootstrap and an "every detail right" metric for structured outputs.
5. Correct `examples/hinglish-support/results/provenance.yaml` to model-written labels.

---

## 6. Proposed order of work

1. Write `case-studies/lab/` (data prep, CPU floor, grader, stats, notebooks) for E1/E2. Runs here.
2. Run the CPU floor on MASSIVE en-US and hi-IN here. First real numbers, no budget needed.
3. Pre-register E1/E2.
4. Run baselines and GPU rungs on the chosen compute.
5. Write the MASSIVE Hindi case study in the Interlock-style format from `TEMPLATE.md`, plus Pord's additions.
6. Repeat for E3, then E5, then the to-verify sets.
