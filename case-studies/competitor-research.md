# How Pord and similar products present proof

Written 21 December 2026.

## How this was researched, and its limits

- **[Fact]** Pages marked "read 21 December 2026" were downloaded directly that day. Pages marked "search summary" were not read directly; their content comes from a web search tool's summary and needs a direct read before anyone quotes it.
- Rows marked "per docs/01" come from `docs/01-thesis-and-problem.md`, checked by its authors on 20 December 2026.
- Labels: **[Fact]** for what a source says, **[Vendor claim]** for a company's statement about its own results, **[Opinion]** for judgement.

## Interlock

Read 21 December 2026: [homepage](https://getinterlock.ai/), [structured extraction case study](https://getinterlock.ai/case-studies/structured-extraction.html), [prior authorization case study](https://getinterlock.ai/case-studies/prior-authorization.html). The homepage says "Backed by Y Combinator" and describes the company as "The infrastructure layer for model training. Custom models, owned by you."

**Structured extraction (Conversational AI).** Dated "Evaluated 22 November 2026. API prices are list prices on 21 November 2026."

- **What they publish [Vendor claim]:** "21% more accurate than Claude Opus 5.5 and 36% more accurate than GPT-6.2 Sol, at up to 164× lower cost". Whole conversation right: Interlock 68.4%, Claude Opus 5.5 with 10 retrieved examples 56.4%, GPT-6.2 Sol with 10 retrieved examples 50.4%. Estimated cost per 1,000 requests: $0.12, $19.62, $6.98. Response time 0.68 s for Interlock. Training "took 2 hours 25 minutes and $9.55 of computing" on 2,800 example conversations.
- **How they benchmark [Vendor claim]:** held-out Schema-Guided Dialogue conversations, "2,901 scored requests from 250 conversations across 18 service domains", graded with the official evaluator. A "pre-registered evaluation protocol", with configurations frozen before a single test run and protocol changes timestamped. Baselines "tuned before testing, as a strong in-house team would tune it", with and without retrieved examples. 95% intervals from a cluster bootstrap. Repeated on MultiWOZ 2.4. A full table of 12 systems, including their own model without the rule layer.
- **How they state cost:** USD per 1,000 requests. Interlock's figure "is an estimate (one GPU, busy 30% of the time)"; frontier figures are list prices.
- **What they leave out [Opinion]:** the GPU type and hourly price behind the $0.12 estimate, the base model's name, per-domain results, and intervals for the headline ratios. They say the per-message gap to Claude Opus 5.5 "is within the margin of error". The four most expensive configurations ran on half the test set. The pipeline is proprietary, and "The full protocol is available on request" rather than published.

**Prior authorization (Healthcare operations).** No date shown on the page.

- **What they publish [Vendor claim]:** "72% of tasks passed against 68% for GPT-6.2 Sol and Claude Sonnet 5.5", "27× cheaper than GPT-6.2 Sol, and 48× cheaper than Claude Sonnet 5.5", 53 s per task against 177 s and 144 s. The full table also lists Claude Opus 5.5 (53%, $3.60), Claude Haiku 5.5 (30%, $0.08) and Qwen3-30B on its own (3%).
- **How they benchmark [Vendor claim]:** Stanford's HealthAdminBench (Apache-2.0), 60 tasks, one run each, the benchmark's own grader and agent code. Frontier agents were run at list prices with no prompt caching.
- **How they state cost:** USD per task. "Interlock's cost is the GPU bill for the run divided by 60 tasks"; frontier cost is list price for the tokens used.
- **What they leave out:** they say it themselves: "one task is worth about 1.7 points, so a gap of a few points is within run-to-run variation". The headline 72% against 68% is a gap of about 2 tasks out of 60. **[Opinion]** The headline still leads with it. No intervals. The GPU type is not named. The system is proprietary.

**Structure [Fact]:** headline, TL;DR with three numbers, chart, "Where this work shows up", real example, "What Interlock built", a four-step methodology, then the full table.

## Orchestra (YC S26, formerly Understudy)

Read 21 December 2026: [orchestra.ai](https://orchestra.ai/).

- **What they publish [Vendor claim]:** a Cedar case study card ("lower model costs at Cedar") and a quote from Cedar's CEO: "At the beginning, we were just using Opus... and we were basically margin negative." The page also links an "AI Economics Benchmark", which was not read here.
- **How they benchmark:** per-customer evals from captured traces ("Turns that work into evals and benchmarks"). No public results table was seen on the homepage.
- **How they state cost:** no public per-request figure was seen on the homepage. Per docs/01, pricing is "tied to the outcomes we deliver".
- **What they leave out [Opinion]:** reproducible numbers on the homepage. The Cedar case study page and the benchmark page still need a direct read.

## Divyam.AI (India)

Read 21 December 2026: [divyam.ai](https://divyam.ai/).

- **What they publish [Vendor claim]:** MakeMyTrip "63% cost reduction", Flash.co "+15% quality uplift, −30% cost savings", PharmEasy "reduced LLM costs by 30% in production", Flebo "cut its LLM costs in half with a custom selector". Also "#1 on RouterArena, the open benchmark for LLM routers, as of Nov 2026", "99.5% of DeepSeek V4 Pro's accuracy" and "87.7% lower cost than DeepSeek V4 Pro on the same 8,400 queries".
- **How they benchmark:** a public router benchmark (RouterArena) plus customer case studies. The method behind the customer figures was not shown on the homepage.
- **How they state cost:** percentages. One example states "Costs per 1K requests use list prices on Claude Opus 5.5 and on the routed model".
- **What they leave out [Opinion]:** for the customer figures: the dataset, held-out size, metric, baseline, intervals, and per-language results, which matter for Indian customers. The individual case study pages still need a direct read.

## Not Diamond

Read 21 December 2026: [notdiamond.ai](https://www.notdiamond.ai/).

- **What they publish [Vendor claim]:** headline tiles "5% Accuracy gains", "50% Cost savings", "2x Faster dev cycles". A Rootly quote: "Not Diamond increased the average accuracy by 39%". An example "Estimated annual savings $1.2M ... 25% lower cost". A claim to be "state-of-the-art across both public benchmarks and production workloads".
- **How they state cost:** percentages and an estimated annual dollar saving.
- **What they leave out [Opinion]:** the benchmark names, sample sizes and baselines behind the tiles, at least on the homepage.

## Martian

Read 21 December 2026: [withmartian.com](https://withmartian.com/). The homepage now leads with interpretability research ("Understanding intelligence"). No cost or routing proof was found on it.

## OpenPipe

Direct fetch of [openpipe.ai](https://openpipe.ai/) returned a 646-byte page with no content on 21 December 2026. From a search summary only:

- **What they publish [Vendor claim]:** Axis: "lower costs by over 95% per token compared to GPT-4-Turbo" ([plushcap copy of the Axis case study](https://www.plushcap.com/content/openpipe/blog/openpipe-axis-case-study)). A headline claim of a fine-tuned model that "outperforms GPT-4 for 1/50th the cost".
- **How they state cost:** per-token ratios against a named OpenAI model.
- **What they leave out [Opinion]:** the multiplier depends on the baseline chosen. Intervals were not seen. Needs a direct read.

## Predibase (Checkr case study)

Direct fetch of predibase.com failed on 21 December 2026. Search summary only.

- **What they publish [Vendor claim]:** [Checkr case study on the Predibase blog](https://predibase.com/blog/how-checkr-streamlines-background-checks-with-fine-tuned-small-language). Fine-tuned Llama-2-7b at "97% accuracy on the easier dataset and 85% on the difficult dataset". Production llama-3-8b-instruct at "90% accuracy for the most challenging 2% of cases". "reduced our inference costs by 5x compared to GPT-4". ".15 sec response times... 30x faster than our GPT-4 experiments".
- **Independent coverage [Fact, press]:** [Computerworld](https://www.computerworld.com/article/3541362/checkr-ditches-gpt-4-for-a-smaller-genai-model-streamlines-background-checks.html) reports GPT-4 reached 88% overall and 82% on messy data (per the search summary; date not confirmed).
- **How they state cost:** a ratio (5x), plus a table listing GPT-4 approaches with no figure for the fine-tuned model, per the search summary.
- **What they leave out:** [ZenML's LLMOps database](https://www.zenml.io/llmops-database/streamlining-background-check-classification-with-fine-tuned-small-language-models) notes that the training data size, evaluation method and exact cost method "aren't fully detailed" and that the post is promotional. **[Fact, third-party opinion]**

## Clouds and gateways

Per docs/01: AWS Bedrock smart routing (gated preview, 1 December 2026) can run in shadow mode to show "projected savings before switching" ([AWS](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/)). LiteLLM plans auto-routing and evals ([SiliconANGLE, 9 Dec 2026](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/)). Neither publishes per-task case studies, as far as docs/01 records.

## Pord, for comparison

**[Fact]** (`examples/hinglish-support/results/report.md`, `docs/decisions.md`):

- Publishes the full candidate list, including failures, with 95% intervals, paired differences, per-language scores and sample sizes, must-pass rate, per-label precision and recall, licence status, and the reason each candidate failed.
- States cost in INR per 1,000 requests, with the price table date and exchange rate, and says whether the cost is from a table, a quote or a measurement.
- Publishes a do-not-switch verdict as the headline.
- Has no real customer case study yet. Its only full result is on a synthetic public set.

## Summary table

| Product | Proof type | Benchmark detail shown | Cost unit | Common gaps |
| --- | --- | --- | --- | --- |
| Interlock | 2 case studies, full tables | held-out public benchmarks, tuned baselines, cluster-bootstrap intervals (extraction) | USD per 1k requests or per task; own cost estimated from GPU | GPU type and price, per-segment results, protocol only on request |
| Orchestra | customer case study + quote | not seen on homepage | outcome-based pricing (per docs/01) | numbers |
| Divyam | customer savings %, RouterArena rank | public router benchmark | % saved | method behind customer figures |
| Not Diamond | headline %, customer quotes | not shown | % saved, annual $ estimate | benchmarks, sizes, baselines |
| OpenPipe | customer stories, multipliers | own evals (search summary) | per-token ratio | baseline choice, intervals |
| Predibase | customer case study | accuracy on two datasets | 5x ratio, latency | data size, method, cost math |
| Pord | report on public set | full table, intervals, per language | INR / 1k requests, basis named | no real customer, synthetic data |

## Gaps for Pord

All of this section is **[Opinion]**. These are suggestions for whoever builds the product (Cursor). No product change was made.

1. **No real startup result.** Every competitor leads with a named customer. Pord has a synthetic practice set and a do-not-switch. One pilot from `docs/pilot.md`, published with permission, would matter more than any extra public benchmark.
2. **The cost line is the weak point.** The one candidate that matched quality failed on a default GPU table, not a measurement. Suggest: record per-request latency and tokens in GPU runs (the manifest says they were omitted), and support a batched-throughput measurement so `cost_basis: measured` is possible.
3. **The baseline is a free-tier stand-in, untuned.** Competitors compare against the model the customer actually pays for. Suggest: a report flag that marks a stand-in baseline in the first lines, and a short "baseline prompt tuned: yes/no" field.
4. **No per-row baseline outputs saved** for the support set, so a case study cannot show a real example side by side. Suggest: keep baseline predictions as a results file, like the GPU jsonl files.
5. **Speed is missing for the best candidates.** Interlock's tables show speed for every system. Suggest: make latency capture part of `import-run`.
6. **Report results as a table, not nested bullets.** `report.md` holds every number a case study needs, but as nested lists. Suggest: an optional summary table at the top.
7. **Provenance is wrong for the support set.** `provenance.yaml` records `labels: human`, but every held-out row was generated by `gpt-5.6-luna` (270 of 300 unreviewed). Suggest: correct it to model labels so the D9 human-agreement gate applies, and have `fetch.py` read the dataset's `source` and `generator` fields into provenance.
8. **Strength to keep:** publishing failures, intervals, per-language results and a do-not-switch headline is rarer than any competitor's proof style found here. That honesty is the thing to protect.

9. **Tuned baselines.** Interlock tunes every frontier baseline on a development split before testing and says so. Pord's practice baseline is an untuned one-line prompt. Suggest: a documented baseline-tuning step on the validation split, with its result recorded in the report.
10. **Pre-registration.** Interlock freezes configurations before the test run and timestamps protocol changes. Suggest: Pord could record a hash of the eval suite and candidate configs before scoring, and print it in the report.
11. **Say when a gap is noise.** Interlock states that its 72% against 68% is within run-to-run variation, yet leads with it. Pord's paired intervals already make this explicit. Suggest keeping the interval next to every headline number.

## Still to read

Orchestra's Cedar case study and AI Economics Benchmark, Divyam's individual case studies, OpenPipe and Predibase pages (direct fetch failed).
