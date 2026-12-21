# How Pord and similar products present proof

Written 21 December 2026.

## How this was researched, and its limits

- **[Fact]** From this session, direct page fetches failed for getinterlock.ai, orchestra.ai, divyam.ai, openpipe.ai, notdiamond.ai, withmartian.com and predibase.com. The session's network does not allow those hosts. No vendor page was read directly for this document.
- What is here comes from: (a) web search result summaries run on 21 December 2026, with the URLs they returned, and (b) sources already cited and dated in `docs/01-thesis-and-problem.md`, checked by the authors on 20 December 2026. Where a row depends on (b), it says "per docs/01".
- Search summaries can be wrong or out of date. Treat every row below as needing a direct read before anything is quoted publicly.
- Labels: **[Fact]** for what a source says, **[Vendor claim]** for a company's statement about its own results, **[Opinion]** for judgement.

## Interlock

- **Source:** https://getinterlock.ai/ (not reachable from this session, 21 December 2026). A web search for its case studies on 21 December 2026 did not return them.
- **What they publish:** per the brief for this work, two case studies, each with a headline result, the task, where that work shows up, a real example, what was built, the methodology, and a full table of every system with quality, cost and speed. **Not verified here.**
- **How they benchmark, how they state cost, what they leave out:** unknown until the pages are read. Not filled in, to avoid inventing it.
- **YC status:** the brief says "recently accepted into YC". A YC company page at https://www.ycombinator.com/companies/interlock appeared in search results, but the search summary does not confirm it is the same company.

## Orchestra (YC S26, formerly Understudy)

Per docs/01 (sources checked 20 December 2026):

- **What they publish [Fact]:** a platform description (gateway, "Decisioning Toolkit" that "Turns that work into evals and benchmarks", control plane where "you approve what changes") and a customer quote from Cedar's CEO. [orchestra.ai](https://orchestra.ai/), [orchestra.ai/platform](https://orchestra.ai/platform)
- **How they benchmark:** per-customer evals built from captured traces. No public benchmark table was recorded in docs/01.
- **How they state cost [Fact]:** pricing "tied to the outcomes we deliver". No public per-request figures recorded.
- **What they leave out [Opinion]:** public, reproducible numbers. The proof is a customer quote and a process description, not a results table.

## Divyam.AI (India)

Per docs/01 (checked 20 December 2026), [divyam.ai](https://divyam.ai/):

- **What they publish [Vendor claim]:** customer savings: MakeMyTrip "63% cost reduction", PharmEasy "reduced LLM costs by 30%", Flebo "50% LLM cost savings", Flash.co "+15% quality uplift, -30% cost savings".
- **How they benchmark [Vendor claim]:** "tests models on your own data and routes each request to the lowest-cost model that meets your quality standards", with shadow mode and drift monitoring.
- **How they state cost [Fact]:** percentages, and standard pricing "a flat 50% of the frontier model's rate".
- **What they leave out [Opinion]:** the dataset, held-out size, metric, baseline model, intervals, per-language results, and what "quality uplift" measures.

## OpenPipe

From a web search on 21 December 2026. Not read directly.

- **What they publish [Vendor claim]:** customer stories. Axis: "lower costs by over 95% per token compared to GPT-4-Turbo" ([plushcap copy of the OpenPipe Axis case study](https://www.plushcap.com/content/openpipe/blog/openpipe-axis-case-study)). A headline claim of a fine-tuned model that "outperforms GPT-4 for 1/50th the cost" (as summarised by search; see [YC profile](https://ycombinator.com/companies/openpipe)).
- **How they benchmark:** the search summary says comparisons are usually on OpenPipe's own eval sets and held-out splits. No third-party benchmark was found. This is the search tool's summary, not a verified reading.
- **How they state cost:** per-token ratios and multipliers (for example 1/50th) against a named OpenAI model.
- **What they leave out [Opinion]:** the multiplier changes with the baseline chosen (GPT-3.5, GPT-4, GPT-4-Turbo). Intervals and per-segment results were not seen.

## Predibase (Checkr case study)

From a web search on 21 December 2026. Not read directly.

- **What they publish [Vendor claim]:** [Checkr case study on the Predibase blog](https://predibase.com/blog/how-checkr-streamlines-background-checks-with-fine-tuned-small-language). Fine-tuned Llama-2-7b at "97% accuracy on the easier dataset and 85% on the difficult dataset". Production llama-3-8b-instruct at "90% accuracy for the most challenging 2% of cases". "reduced our inference costs by 5x compared to GPT-4". ".15 sec response times... 30x faster than our GPT-4 experiments".
- **Independent coverage [Fact, press]:** [Computerworld](https://www.computerworld.com/article/3541362/checkr-ditches-gpt-4-for-a-smaller-genai-model-streamlines-background-checks.html) reports GPT-4 reached 88% overall and 82% on messy data (per the search summary; date not confirmed).
- **How they state cost:** a ratio (5x), plus a table listing GPT-4 approaches with no figure for the fine-tuned model, per the search summary.
- **What they leave out:** [ZenML's LLMOps database](https://www.zenml.io/llmops-database/streamlining-background-check-classification-with-fine-tuned-small-language-models) notes that the training data size, evaluation method and exact cost method "aren't fully detailed" and that the post is promotional. **[Fact, third-party opinion]**

## Not Diamond, Martian

Routers that pick a model per request. Their pages could not be fetched and no proof was gathered for them in this pass. They are listed so a later pass covers them.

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
| Interlock | case studies (per brief) | unverified | unverified | unverified |
| Orchestra | process + customer quote | none public (per docs/01) | outcome-based pricing | numbers |
| Divyam | customer savings % | none public | % saved; 50% of frontier rate | method, data, baseline |
| OpenPipe | customer stories, multipliers | own evals (search summary) | per-token ratio | baseline choice, intervals |
| Predibase | customer case study | accuracy on two datasets | 5x ratio, latency | data size, method, cost math |
| Pord | report on public set | full table, intervals, per language | INR / 1k requests, basis named | no real customer, synthetic data |

## Gaps for Pord

All of this section is **[Opinion]**. These are suggestions for whoever builds the product (Cursor). No product change was made.

1. **No real startup result.** Every competitor leads with a named customer. Pord has a synthetic practice set and a do-not-switch. One pilot from `docs/pilot.md`, published with permission, would matter more than any extra public benchmark.
2. **The cost line is the weak point.** The one candidate that matched quality failed on a default GPU table, not a measurement. Suggest: record per-request latency and tokens in GPU runs (the manifest says they were omitted), and support a batched-throughput measurement so `cost_basis: measured` is possible.
3. **The baseline is a free-tier stand-in, untuned.** Competitors compare against the model the customer actually pays for. Suggest: a report flag that marks a stand-in baseline in the first lines, and a short "baseline prompt tuned: yes/no" field.
4. **No per-row baseline outputs saved** for the support set, so a case study cannot show a real example side by side. Suggest: keep baseline predictions as a results file, like the GPU jsonl files.
5. **Speed is missing for the best candidates.** Interlock-style tables (per the brief) show speed for every system. Suggest: make latency capture part of `import-run`.
6. **Report results as a table, not nested bullets.** `report.md` holds every number a case study needs, but as nested lists. Suggest: an optional summary table at the top.
7. **Provenance wording.** Labels are recorded as `human` with zero human checks. Suggest: a distinct value for "dataset author labels, unverified".
8. **Strength to keep:** publishing failures, intervals, per-language results and a do-not-switch headline is rarer than any competitor's proof style found here. That honesty is the thing to protect.

## To finish this document

Allow these hosts for a later session, then read each page directly and replace every search-summary row: getinterlock.ai, orchestra.ai, divyam.ai, openpipe.ai, predibase.com, notdiamond.ai, withmartian.com.
