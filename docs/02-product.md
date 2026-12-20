# 02. Product

**Project:** working name "Orchestra India" (name to be decided).
**Status:** pillar document, draft 1, 20 December 2026 (IST).
**Companion:** [01-thesis-and-problem.md](01-thesis-and-problem.md). Index: [00-index.md](00-index.md).

---

## 0. How to read this document

- **[Fact]** marks something a cited source says. **[Assumption]** marks something unverified. **[Opinion]** marks a recommendation. **[Decision]** marks something Priyansh needs to decide; all decisions are collected in section 20.
- This document describes what to build and why. It does not lock implementation choices that should be validated first.
- The thesis document explains the problem, market, competition and legal context. This document does not repeat that analysis.

---

## 1. Product vision

### 1.1 Vision statement

**[Opinion]** Give an Indian startup a way to move its AI, task by task, from rented frontier APIs to models it owns and runs where it chooses, with proof on its own data at every step.

### 1.2 One-sentence product

A local-first toolkit that takes a startup's AI logs, builds evals for each task, tries cheaper options in order (prompt fixes, existing smaller or open models, then a small model trained on the startup's own work), and exports the winner as a deployable bundle the startup owns, with gradual rollout, fallback and rollback.

### 1.3 The long-term picture

Over time, the product becomes the startup's own AI control layer across text, documents and voice. It keeps finding tasks that can move to owned models, retrains and re-tests those models as new work arrives, keeps frontier models only for hard cases, and keeps records of where data was processed and how quality was checked.

### 1.4 What makes this different from Orchestra

**[Opinion]** Orchestra already offers customer-owned models and on-prem deployment ([Launch YC](https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud)). Our differences should be:
- **Local-first by default.** The tool runs in the startup's environment; no account or upload is required.
- **Self-serve for startups.** A command-line workflow a small team can run without a sales process.
- **Indian languages and code-mixed text.** Language detection, per-language evals and costs, Indian open models as candidates.
- **Deployable bundles for modest hardware.** The output is a package the startup can run on one GPU, in its own cloud, or on a laptop for testing.
- **Data provenance and location records.** Every training example has a recorded source; every candidate has a recorded processing location.

---

## 2. Product principles

1. **Proof before change.** Nothing is recommended for production without held-out evaluation against the current setup.
2. **Cheapest fix first.** Try prompt and format changes, then existing cheaper models, then training. Training is not the goal; a good result is.
3. **The startup owns the result.** Models, adapters, evals and reports belong to the startup and can be exported in open formats.
4. **Local-first.** Data stays where the startup runs the tool unless the startup explicitly chooses otherwise.
5. **Human approval.** No production change happens without a person approving it.
6. **Safe by default.** Every switch has fallback and one-step rollback.
7. **Honest reporting.** Reports show uncertainty, sample sizes, per-language results and full costs, including GPU cost.
8. **Legal hygiene.** Training data provenance is recorded, and frontier-model outputs are flagged before training.
9. **Small and inspectable.** Prefer simple files and formats that engineers can read and version.
10. **Measure in the user's terms.** Costs in rupees, quality per language, latency at realistic load.

---

## 3. Target user and jobs to be done

### 3.1 Primary user

**[Assumption]** The CTO, founding engineer or lead AI engineer at an Indian AI-native startup of roughly 5 to 50 people. They:
- Ship AI features on frontier APIs.
- Watch a growing AI bill.
- Have no dedicated ML infrastructure team.
- Are comfortable with Python and command-line tools.
- Are careful about production quality.

### 3.2 Secondary users

- **Founder or finance lead:** wants to understand cost per task and whether a change saved money.
- **Startup selling to regulated customers:** needs to show where data is processed and may need customer-hosted deployment.

### 3.3 Jobs to be done

| Job | Current workaround | What success looks like |
| --- | --- | --- |
| Understand where AI money goes | Provider dashboards, spreadsheets | Cost and volume per task and per language |
| Know if a cheaper model is good enough | Manual spot checks | Held-out eval with per-language results |
| Get a cheaper option running | Ad hoc fine-tuning scripts | A deployable bundle with instructions |
| Switch without breaking production | Risky one-time cutover | Gradual rollout, fallback, rollback |
| Keep quality from drifting | None, or manual checks | Re-evaluation on new traces |
| Satisfy customer questions about data location | Manual explanations | A record of where each task runs |

---

## 4. Scope

### 4.1 What we are building first (version 0, "the local toolkit")

**[Opinion]** A local command-line tool, with an optional local report viewer, that works on one task at a time from exported logs:

1. Import traces for a task.
2. Profile the task: volume, cost, languages, output types.
3. Help define evals and build train, validation and held-out splits.
4. Evaluate the current setup as the baseline.
5. Evaluate cheaper candidates: prompt or format variants, and two or three existing open models, including at least one Indian model.
6. If needed and allowed, fine-tune one or two small open models with LoRA on the startup's own data.
7. Produce a comparison report with quality, cost, latency and hardware needs.
8. Export the chosen candidate as a deployable bundle.
9. Provide a rollout plan and, optionally, a thin self-hosted proxy that supports shadow mode, gradual rollout, fallback and rollback.

### 4.2 What we are explicitly not building first

- A hosted SaaS that receives customer data.
- GPU hosting or model serving as a service.
- Voice (speech-to-text, text-to-speech) support.
- Coding-agent spend management.
- Reinforcement learning or preference optimisation.
- Automatic production changes without approval.
- Multi-tenant dashboards, billing, user management.
- Enterprise compliance certifications.
- Agent frameworks or orchestration of multi-step agents beyond recording their model calls.
- A general-purpose LLM gateway competing with LiteLLM on provider coverage.

### 4.3 Why this scope [Opinion]

The first version should answer the core question: can we prove, on real or realistic Indian-language tasks, that a cheaper or trained small model is good enough, and hand over something deployable? Everything else can wait.

---

## 5. End-to-end user flow

### 5.1 Flow overview

~~~
Exported logs ──> import ──> profile ──> define task + evals ──> baseline
                                                               │
                    ┌──────────────────────────────────────────┘
                    v
        candidates: prompt fixes ──> existing small/open models ──> trained small model
                    │
                    v
        held-out evaluation + human review ──> report ──> approve
                                                          │
                                                          v
                                       export bundle ──> deploy locally
                                                          │
                                                          v
                              shadow ──> 5% ──> 25% ──> 50% ──> 100%  (fallback, rollback)
                                                          │
                                                          v
                                             monitor and re-evaluate
~~~

The rollout percentages follow the staged approach described in earlier discussion of Orchestra. They are defaults to validate, not fixed rules.

### 5.2 Step by step

1. **Install.** The engineer installs the tool locally (for example with a Python package manager). No sign-up.
2. **Import.** The engineer points the tool at exported logs (JSONL or CSV) or at a local trace store. The tool maps fields to the trace schema.
3. **Profile.** The tool reports number of traces, time range, models used, token counts, estimated cost, languages and scripts, output formats, and errors.
4. **Define the task.** The engineer names the task and, if logs mix tasks, assigns traces to tasks by rules (for example a tag, a prompt prefix, or a route).
5. **Define good.** The tool proposes eval criteria from sampled examples. The engineer edits, adds checks, and labels a small sample by hand.
6. **Split data.** The tool creates train, validation and held-out sets, grouped so near-duplicates and the same conversation do not leak across splits, and stratified by language.
7. **Baseline.** The tool scores the current model's outputs on the held-out set.
8. **Try cheaper options.** The tool runs prompt and format variants and existing candidate models, scoring each the same way.
9. **Train if needed.** If no cheaper option passes, and training data is allowed, the tool fine-tunes small open models.
10. **Review.** The engineer reviews disagreements between candidates and the baseline, and labels a sample.
11. **Report.** The tool produces a report with a recommendation and the evidence.
12. **Approve and export.** The engineer approves a candidate; the tool exports a bundle.
13. **Deploy.** The engineer deploys the bundle on chosen hardware using the included instructions.
14. **Roll out.** Shadow first, then staged traffic, with fallback to the current model and one-step rollback.
15. **Monitor.** New traces are re-evaluated; quality drops or cost changes are flagged.

### 5.3 Example commands (illustrative only)

~~~
ownai import logs/support.jsonl --map mappings/support.yaml
ownai profile --task ticket-classification
ownai evals suggest --task ticket-classification
ownai split --task ticket-classification --by-language
ownai baseline --task ticket-classification
ownai candidates run --task ticket-classification --config candidates.yaml
ownai train --task ticket-classification --base <small-open-model> --method lora
ownai report --task ticket-classification --out reports/ticket-classification.html
ownai bundle export --task ticket-classification --candidate <id> --target vllm
~~~

"ownai" is a placeholder name.

---

## 6. Core concepts and conceptual data model

### 6.1 Concepts

- **Project:** one startup's local workspace.
- **Task:** a repeated kind of AI work with its own definition of good.
- **Trace:** one recorded model call: input messages, output, model, tokens, cost, latency, time, tags, and optional feedback.
- **Language label:** detected language and script, including code-mixed labels such as Hinglish.
- **Eval suite:** the criteria and scoring methods for a task, versioned.
- **Dataset split:** train, validation, held-out, and optionally a "challenge" set of hard or rare cases.
- **Label:** a human judgement on an example or output.
- **Candidate:** an option for a task: the baseline, a prompt variant, an existing model, a trained model, or a cascade (small model first, fallback to the frontier model).
- **Run:** one evaluation of one candidate on one split, with scores, costs and latency.
- **Training job:** a fine-tuning run with its data provenance and configuration.
- **Bundle:** an exportable package for deploying a candidate.
- **Rollout:** a staged move of live traffic to a bundle, with recorded approvals.
- **Report:** a human-readable comparison of candidates for a task.

### 6.2 Conceptual entities and key fields

| Entity | Key fields |
| --- | --- |
| Trace | id, task_id, timestamp, provider, model, input_messages, output, input_tokens, output_tokens, cost_original, cost_inr, latency_ms, status, tags, feedback, language, script, source_file |
| Task | id, name, description, assignment_rules, output_type (label, JSON, free text), current_model |
| EvalSuite | id, task_id, version, criteria[], scoring_methods[], tolerance, judge_config |
| Criterion | id, name, description, type (exact, schema, rule, judge, human), weight, must_pass |
| Split | id, task_id, version, train_ids, validation_ids, heldout_ids, challenge_ids, grouping_key |
| Label | id, trace_id, criterion_id, value, labeller, timestamp, notes |
| Candidate | id, task_id, type, model_ref, prompt_ref, decoding_params, hardware_profile, data_location |
| TrainingJob | id, task_id, base_model, base_licence, method, hyperparameters, data_provenance_summary, output_adapter_path |
| Provenance | example_id, source_type (human, frontier_output, open_model_output, synthetic), provider, licence_or_terms_note, allowed_for_training |
| Run | id, candidate_id, split_id, eval_suite_version, scores_overall, scores_by_language, cost, latency_percentiles, failures |
| Bundle | id, candidate_id, format, files, manifest, checksums, licence_notes |
| Rollout | id, bundle_id, stage, traffic_share, approvals[], metrics, rollback_target |

### 6.3 Storage [Opinion]

Use plain files in a project folder: JSONL for traces, YAML or JSON for configs, Parquet or JSONL for results, Markdown and HTML for reports. A local SQLite or DuckDB database can index them. This keeps everything inspectable and easy to version. The exact choice is not locked.

---

## 7. Functional requirements for the first version

Requirements are numbered for reference. "Must" means required for version 0. "Should" means important but can slip. "Could" means optional.

### 7.1 Import and normalisation

- **FR-1 (Must).** Import traces from JSONL and CSV files.
- **FR-2 (Must).** Map arbitrary input fields to the trace schema through a mapping file.
- **FR-3 (Must).** Support chat-style inputs (lists of messages) and single-prompt inputs.
- **FR-4 (Must).** Preserve the original record for audit.
- **FR-5 (Should).** Import from common observability exports, added one format at a time based on what target users actually use.
- **FR-6 (Should).** Optionally capture traces through a local proxy in front of the provider, writing to local storage only.
- **FR-7 (Must).** Report import errors clearly, with counts and example rows.

### 7.2 Profiling and task definition

- **FR-8 (Must).** Profile a dataset: counts, time range, models, tokens, cost, languages, output types, error rates.
- **FR-9 (Must).** Detect language and script per trace, including romanised Hindi and code-mixed text, and record confidence.
- **FR-10 (Must).** Let the user assign traces to tasks by rules.
- **FR-11 (Should).** Suggest task clusters automatically, for the user to confirm.
- **FR-12 (Must).** Estimate cost in the original currency and in rupees, using a price table the user can edit. If token counts are missing, estimate them and mark them as estimates.

### 7.3 Eval definition

- **FR-13 (Must).** Support deterministic checks: exact match, label match, JSON schema validity, required fields, regex, length limits, allowed values.
- **FR-14 (Must).** Support rubric-based judging by a model, with the judge model chosen by the user (including a local open model).
- **FR-15 (Must).** Support human labels imported from a CSV or entered through a simple local review screen.
- **FR-16 (Should).** Suggest criteria by sampling traces and summarising patterns, using a model the user chooses.
- **FR-17 (Must).** Version eval suites; every run records the eval version.
- **FR-18 (Must).** Mark criteria as must-pass or weighted.

### 7.4 Splitting

- **FR-19 (Must).** Create train, validation and held-out splits with a fixed random seed.
- **FR-20 (Must).** Group related traces (same conversation, session, user or near-duplicate input) so they stay in one split.
- **FR-21 (Must).** Stratify by language where possible, and report split sizes per language.
- **FR-22 (Should).** Allow a challenge set for rare or high-risk cases.
- **FR-23 (Must).** Warn when a split is too small for a reliable comparison.

### 7.5 Candidates and evaluation runs

- **FR-24 (Must).** Evaluate the baseline on the held-out set.
- **FR-25 (Must).** Run prompt or format variants on the baseline or cheaper models.
- **FR-26 (Must).** Run existing open models locally or through an endpoint the user configures.
- **FR-27 (Must).** Run cheaper hosted models as candidates if the user provides keys, clearly marking where data goes.
- **FR-28 (Must).** Record outputs, scores, tokens, cost and latency for every candidate and example.
- **FR-29 (Must).** Support structured output settings per candidate where the serving backend supports them.
- **FR-30 (Should).** Support cascades: a candidate handles a request, and low-confidence or failed outputs fall back to the baseline.
- **FR-31 (Must).** Cache candidate outputs so reruns do not repeat work.

### 7.6 Training

- **FR-32 (Must).** Fine-tune a small open model with LoRA on the training split.
- **FR-33 (Must).** Check training data provenance before training and warn or block according to the user's policy when frontier-model outputs are included.
- **FR-34 (Must).** Use the validation split for choosing checkpoints and settings; never the held-out split.
- **FR-35 (Should).** Support training on a local GPU or a rented GPU the user controls.
- **FR-36 (Should).** Support quantised training methods to fit modest GPUs, if quality holds.
- **FR-37 (Could).** Generate extra training examples using open models, labelled as synthetic.

### 7.7 Reporting

- **FR-38 (Must).** Produce a report per task comparing all candidates with the baseline.
- **FR-39 (Must).** Show overall and per-language quality, with sample sizes and uncertainty ranges.
- **FR-40 (Must).** Show cost per 1,000 requests in rupees, including estimated serving cost for self-hosted candidates at stated utilisation assumptions.
- **FR-41 (Must).** Show latency (median and high percentile) measured on the evaluation hardware, and name that hardware.
- **FR-42 (Must).** Show failure examples and disagreements for review.
- **FR-43 (Must).** State the recommendation and why, including "do not switch" when nothing passes.
- **FR-44 (Should).** Export reports as Markdown and HTML.

### 7.8 Bundles and deployment

- **FR-45 (Must).** Export a bundle containing the model or adapter reference, prompt template, decoding settings, output schema, eval suite version, licence notes and checksums.
- **FR-46 (Must).** Include deployment instructions for at least one serving target.
- **FR-47 (Should).** Export quantised formats for modest hardware.
- **FR-48 (Should).** Provide a smoke test that runs the bundle on sample inputs and checks outputs.

### 7.9 Rollout and safety

- **FR-49 (Should).** Provide a thin self-hosted proxy that can send traffic in shadow mode to a bundle.
- **FR-50 (Should).** Support staged traffic shares with recorded approval for each stage.
- **FR-51 (Should).** Fall back to the baseline on errors, timeouts or invalid outputs.
- **FR-52 (Should).** Support one-step rollback to the previous route.
- **FR-53 (Could).** Compare shadow outputs with baseline outputs using the eval suite.

If the proxy is deferred, version 0 still produces a written rollout plan.

### 7.10 Privacy and local operation

- **FR-54 (Must).** Work fully offline after models are downloaded, except for calls the user explicitly configures to external providers.
- **FR-55 (Must).** Send no telemetry by default.
- **FR-56 (Must).** Offer optional redaction of personal data fields before processing or sharing reports.
- **FR-57 (Must).** Keep API keys in local environment variables or a local secrets file excluded from version control.

---

## 8. Evaluation methodology

### 8.1 Principles

- **The startup defines good.** The tool proposes; the engineer decides.
- **Held-out means held-out.** No training, prompt tuning or candidate selection on the held-out set.
- **Report by language.** An overall score can hide failures in one language.
- **Show uncertainty.** Small test sets give noisy results.
- **Humans check the checkers.** Judges and rules are validated against human labels.

### 8.2 Choosing scoring methods by output type

| Output type | Primary scoring | Secondary scoring |
| --- | --- | --- |
| Classification or routing label | Exact match, per-class precision and recall | Confusion matrix by language |
| Extraction or JSON | Schema validity plus field-level match | Human review of mismatches |
| Short generated text (summaries, replies) | Rubric judge plus must-pass rules | Human labels on a sample |
| Tool calls | Correct tool and valid arguments | Task completion if observable |

### 8.3 Held-out sets

- Split by group, not by row, when traces are related.
- Keep the time order in mind: a held-out set from a later period can reveal drift.
- Keep per-language minimum sizes in mind; if a language has too few examples, report it as insufficient rather than passing.
- Store the split definition and seed so results can be reproduced.

The minimum sizes are **[Decision]** and should be set after seeing real data. As a starting rule of thumb, treat results from very small per-language sets as indicative only.

### 8.4 Judges

Model judges are useful for open-ended outputs but have known weaknesses. For version 0:
- Use a written rubric with concrete criteria.
- Ask the judge for criterion-level verdicts, not one overall score.
- Check judge agreement with human labels on a sample, and report that agreement.
- Prefer a judge that is not the same model as a candidate, to reduce bias.
- Allow a local open model as judge, so judging can stay local. Its reliability must be checked.
- Judge quality on Hindi, Hinglish and regional languages must be validated separately. **[Assumption]** Judges may be less reliable on code-mixed text.

### 8.5 Human labels

- Label a sample of held-out examples, including disagreements between candidates.
- Use simple labels: pass, fail, or better, same, worse than baseline.
- Record who labelled and when.
- Where possible, have two people label an overlap sample to check consistency.

### 8.6 Tolerances and pass rules

A candidate passes for a task if:
1. It meets every must-pass criterion at least as well as the baseline, within tolerance.
2. Its overall quality is not worse than the baseline by more than the allowed tolerance.
3. No language with enough examples is worse than the baseline by more than the allowed tolerance.
4. Its latency meets the task's limit, if one is set.
5. Its total cost is lower than the baseline, including serving cost.

Tolerances are set per task by the startup. Defaults are **[Decision]**. Comparisons should use paired results on the same examples and report a confidence interval for the difference.

### 8.7 Cost methodology

- For hosted candidates: tokens times price, using recorded tokens where available.
- For self-hosted candidates: GPU hourly cost divided by throughput, at stated utilisation. Low utilisation raises cost per request, so show several utilisation levels.
- Convert to rupees with a stated exchange rate and date.
- Include engineering and operations cost only as a note, not a number, unless the startup provides estimates.

---

## 9. Training approach

### 9.1 When to train

Train only when:
- Prompt fixes and existing cheaper models do not pass the eval.
- There is enough training data for the task.
- The training data is allowed to be used for training.
- The expected volume justifies the effort and serving cost.

Orchestra's own walkthrough shows training skipped when "A smaller model already passes" ([Orchestra platform](https://orchestra.ai/platform)). We follow the same logic.

### 9.2 LoRA

**[Opinion]** Use LoRA (low-rank adaptation) as the default fine-tuning method. It trains a small adapter instead of all weights, which reduces memory needs and produces small artefacts that are easy to store, version and serve. Several LoRA adapters for different tasks can share one base model on one GPU, which suits startups with many small tasks.

### 9.3 Base model choices

**[Fact]** Hugging Face metadata lists Apache 2.0 licences for small Qwen models (for example Qwen3.5-2B, 4B and 9B, and Qwen3-4B and 8B) and for Sarvam models (sarvam-m, about 23.6B parameters; sarvam-30b, about 32.2B parameters). Gemma 3 4B uses the Gemma licence and is gated (Hugging Face API, checked 20 December 2026).

**[Opinion]** Candidates for the first experiments:
- A small multilingual open model in the 2B to 9B range with a permissive licence.
- An Indian open model, if it fits the available hardware. Sarvam-m and Sarvam-30B are larger and need more memory.

Selection criteria: quality on the task and languages, licence, size and memory, serving support, and tokenizer efficiency in the target languages. No base model is locked before the benchmark.

### 9.4 Data preparation

1. Start from traces assigned to the task.
2. Remove failures, errors and empty outputs.
3. Prefer targets in this order: human-written or human-corrected outputs, then outputs verified by must-pass checks, then baseline outputs if allowed.
4. Record provenance for every example.
5. Remove or mask personal data where the startup requires it.
6. Deduplicate and remove near-duplicates across splits.
7. Balance or at least track languages.
8. Format inputs exactly as they will appear in production, including system prompts.

### 9.5 Training data from frontier outputs

**[Fact]** OpenAI's business terms restrict using outputs to develop competing models, with limited exceptions such as certain classifiers not distributed to third parties ([OpenAI](https://openai.com/policies/services-agreement/)). Anthropic's commercial terms restrict using its services to train competing AI models ([Anthropic](https://www.anthropic.com/legal/commercial-terms)).

**[Opinion]** Product behaviour:
- Record whether each target output came from a frontier model.
- Show a clear warning before training on frontier outputs, naming the provider.
- Offer alternatives: human labels, verified outputs, open-model generated data.
- Let the startup set a policy (warn, or block).
- Do not claim the product makes any training legally safe. Recommend legal review.

### 9.6 Training outputs

Each training job saves: adapter weights, base model reference and licence, training configuration, data summary with provenance counts, validation results, and logs.

---

## 10. Local deployment targets and bundle format

### 10.1 Deployment targets

| Target | Use | Notes |
| --- | --- | --- |
| Local laptop or workstation | Testing and demos | Quantised formats help run small models without a data-centre GPU. |
| Single rented GPU | Startup production | Can serve several small models or LoRA adapters. |
| Own cloud account in an Indian region | Startup production, data location needs | Startup controls location. |
| Managed open-model endpoint in India | If the startup accepts hosted open models | For example India-hosted services such as Sarvam Token Factory or E2E Blaze; these do not give ownership of serving, but may run open models ([MarkTechPost](https://www.marktechpost.com/2026/11/17/sarvam-token-factory-india-inference-platform/), [E2E](https://www.e2enetworks.com/blaze)). Whether they accept custom adapters is unknown. |
| Customer environment | Startups selling to regulated customers | Later. |

### 10.2 Serving software [Opinion]

- **Server GPU serving:** a widely used open-source serving engine that supports LoRA adapters and an OpenAI-compatible API.
- **Local or CPU-friendly serving:** a lightweight runtime that runs quantised model files.

The exact engines are not locked.

### 10.3 Bundle format (proposed)

~~~
bundle-<task>-<candidate>-<version>/
  manifest.json          # task, candidate, versions, base model, licence, checksums
  model/                 # adapter weights or quantised model, or a reference to download
  prompt/                # prompt template and system prompt
  schema/                # output schema, if any
  eval/                  # eval suite version and held-out results summary
  deploy/                # instructions and example configs per target
  provenance.json        # training data sources summary, terms notes
  REPORT.md              # the comparison report
~~~

Requirements:
- Open, documented formats.
- Checksums for integrity.
- Licence notes for base model and adapter.
- No customer data inside the bundle unless the startup chooses to include samples.

---

## 11. Safety: rollout, fallback, rollback, approval

### 11.1 Stages

1. **Offline eval:** held-out comparison.
2. **Shadow:** the bundle receives a copy of live requests but its answers are not shown to users; outputs are compared.
3. **Canary:** a small share of live traffic (for example 5 percent).
4. **Ramp:** larger shares (for example 25 percent, then 50 percent).
5. **Full:** 100 percent for that task, with baseline kept available as fallback for a period.

### 11.2 Fallback

- On timeout, error, invalid output or failed must-pass check, send the request to the baseline.
- Log every fallback with its reason.
- Track fallback rate as a health metric.

### 11.3 Rollback

- One command or setting returns all traffic for a task to the previous route.
- Keep previous bundles.

### 11.4 Approval

- Each stage change requires a recorded approval: who, when, and the evidence seen.
- The tool never changes production on its own.

### 11.5 Guardrails for cascades

If a cascade sends some requests to the baseline, report the share sent to the baseline and its effect on cost.

---

## 12. Privacy and local-first design

### 12.1 Principles

- Data stays in the startup's environment by default.
- No required accounts, uploads or telemetry.
- External calls happen only when the user configures them, and are listed in reports.

### 12.2 Data handling

- Store project data in a local folder the user controls.
- Provide redaction for common personal data patterns (phone numbers, emails, IDs), with review, since automatic redaction is imperfect.
- Reports should be shareable without raw traces; include an option to omit examples.

### 12.3 Network behaviour

- Document every network call the tool can make: model downloads, hosted candidate calls, judge calls.
- Provide an offline mode that refuses network calls.

### 12.4 Why this matters

**[Opinion]** Local-first reduces trust barriers and legal exposure (see thesis section 9.3), and matches startups that cannot share customer data.

---

## 13. Architecture options and recommended stack for version 0

### 13.1 Options

| Option | Description | Pros | Cons |
| --- | --- | --- | --- |
| A. Local CLI in Python | Command-line tool, local files, optional local report viewer | Simple, local-first, fits ML ecosystem | Less visual |
| B. Local CLI plus local web UI | Adds a browser UI served locally | Easier review and labelling | More work |
| C. Self-hosted service | Server app with dashboard | Closer to production use | Heavier, more setup |
| D. Hosted SaaS | We host and receive data | Easy onboarding | Breaks local-first |

### 13.2 Recommendation [Opinion]

Start with **Option A**, and add a local review screen from **Option B** only if labelling is painful without it. Add the thin proxy for shadow and rollout after the offline loop works.

### 13.3 Suggested components

| Component | Suggested choice | Reason |
| --- | --- | --- |
| Language | Python | ML and eval ecosystem |
| CLI framework | A standard Python CLI library | Fast to build |
| Data | JSONL, YAML, DuckDB or SQLite | Inspectable, local |
| Model access for candidates | OpenAI-compatible client plus local serving | Works with hosted and local models |
| Local serving for eval | A GPU serving engine or a lightweight quantised runtime | Depends on hardware |
| Training | A LoRA-capable training library | Standard approach |
| Language detection | An existing language identification library, checked on Hinglish | Must be validated |
| Reports | Markdown and HTML | Easy to share |

These are suggestions. Each should be confirmed during the first build.

### 13.4 Hardware for development [Assumption]

Development and the public benchmark will need access to at least one GPU for training and serving small models, either local or rented. The cost should be estimated before starting.

---

## 14. Milestones for a first build

Durations are rough estimates for one focused builder and should be revised.

| Milestone | Outcome | Rough duration |
| --- | --- | --- |
| M0. Public benchmark design | Choose a task, build or collect a Hinglish and Hindi task set, define evals | 3 to 5 days |
| M1. Import, profile, split | Logs imported, profiled, language-labelled, split | 1 week |
| M2. Eval engine and baseline | Deterministic checks, judge, human labels, baseline scored | 1 week |
| M3. Candidates | Prompt variants and existing open models evaluated | 1 week |
| M4. Training | LoRA fine-tuning with provenance checks | 1 to 2 weeks |
| M5. Report and bundle | Comparison report and deployable bundle with smoke test | 1 week |
| M6. Shadow and rollout proxy (optional for v0) | Shadow mode, staged rollout, fallback, rollback | 1 to 2 weeks |

M0 doubles as the validation test H3 in the thesis document.

---

## 15. Acceptance criteria for version 0

1. A user can import a JSONL log of at least one task and see a profile with languages and costs.
2. The tool creates reproducible splits with no group leakage, stratified by language.
3. The baseline and at least three candidates (one prompt variant, two open models including one Indian model) can be evaluated on the same held-out set.
4. At least one small model can be fine-tuned with LoRA and evaluated on the held-out set.
5. Training on frontier outputs triggers a provenance warning.
6. The report shows per-language quality, sample sizes, uncertainty, cost in rupees and latency, and a recommendation including "do not switch".
7. A bundle can be exported and passes its smoke test on sample inputs.
8. The whole flow runs without uploading data anywhere, apart from calls the user configured.
9. Results can be reproduced from saved configs and seeds.
10. The public benchmark report exists and compares frontier, cheaper open and trained small models.

---

## 16. Metrics

### 16.1 Product quality metrics

- Agreement between judge and human labels.
- Share of tasks where the tool finds a passing cheaper candidate.
- Share of recommendations later confirmed in shadow or canary.
- Time from import to report.

### 16.2 User value metrics

- Cost per 1,000 requests before and after, in rupees.
- Share of a startup's AI traffic moved to owned models.
- Quality maintained per language after switching.
- Fallback rate and rollback count.

### 16.3 Adoption and validation metrics

- Number of startups that run the tool on their own logs.
- Number that deploy a bundle.
- Number that keep using it after a month.
- Qualitative: do they value ownership, or only cost?

### 16.4 Learning metric for the founder [Opinion]

Whether Priyansh wants to keep working on this after the first benchmark and first user runs, independent of payment.

---

## 17. Ambitious later version

**[Opinion]** If version 0 works and validation supports the thesis:

- **Continuous loop:** automatic re-evaluation on new traces, drift detection, retraining suggestions.
- **Many tasks:** portfolio view of all tasks, ranked by savings and readiness to move local.
- **Voice:** separate evaluation and local options for speech-to-text, language model and text-to-speech, including Indian speech models.
- **Documents:** OCR and document extraction tasks in Indian languages.
- **Deployment manager:** deploy bundles to the startup's cloud, manage several adapters on one GPU, monitor serving.
- **Customer-hosted mode:** package for deployment inside a bank or insurer environment, with data-location records.
- **Team features:** approvals, audit logs, shared eval libraries.
- **Task recipes:** reusable eval templates for common Indian startup tasks.
- **Advanced training:** only later, methods beyond LoRA if they prove useful.

The long-term product is the startup's own AI infrastructure layer: it decides, with proof, which tasks run on owned models and which still need frontier models.

---

## 18. Product risks

| Risk | Mitigation |
| --- | --- |
| Evals do not reflect real quality | Human labels, judge agreement checks, shadow mode |
| Language detection errors on Hinglish | Validate detection on labelled samples |
| Training adds little over cheaper existing models | Keep cheapest-fix-first; report honestly |
| Local setup is too hard | Good defaults, clear docs, smoke tests |
| Bundle does not run on target hardware | Test on target hardware profiles |
| Legal risk from training data | Provenance tracking and warnings |
| Scope creep into gateway or hosting | Keep the "not building" list visible |
| Users want a service, not a tool | Test in validation; consider services later |

---

## 19. Relationship to validation

The product should be built alongside validation, not ahead of it. M0 (public benchmark) and early user runs are validation steps. If validation shows startups want only routing and lower cost, the product may need to change, for example to focus on evals and proof without training.

---

## 20. Decisions for Priyansh

1. **Name.** Keep "Orchestra India" as a working name, or choose another.
2. **First task type.** Classification, extraction, summarisation or support replies.
3. **First languages.** English plus Hindi and Hinglish, or include a regional language.
4. **First user.** Cost-driven startups, or startups selling to regulated customers.
5. **Local-first strictness.** Fully local only, or optional hosted features later.
6. **Open source or closed.** Open source may build trust with engineers; closed may help later monetisation.
7. **Proxy in version 0.** Include shadow and rollout proxy, or only a written rollout plan.
8. **Training data policy.** Warn or block when training data includes frontier-model outputs.
9. **Default tolerances.** How much quality loss, if any, is acceptable for a cheaper candidate.
10. **Voice timing.** Second phase or later.
11. **Validation first or build first.** Whether to run startup conversations before or alongside M0.
12. **Business model.** To be decided after validation.

---

## 21. Sources

- Orchestra platform: https://orchestra.ai/platform
- Launch YC, Understudy: https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud
- OpenAI Services Agreement: https://openai.com/policies/services-agreement/
- Anthropic Commercial Terms: https://www.anthropic.com/legal/commercial-terms
- Sarvam Token Factory, MarkTechPost: https://www.marktechpost.com/2026/11/17/sarvam-token-factory-india-inference-platform/
- E2E Networks Blaze: https://www.e2enetworks.com/blaze
- Hugging Face model metadata, for example: https://huggingface.co/Qwen/Qwen3.5-4B and https://huggingface.co/sarvamai/sarvam-m
