# 01. Thesis and Problem

**Project:** working name "Orchestra India" (name to be decided). An India-specific, local-first toolkit that helps a startup move its AI tasks from rented frontier APIs to models it owns and runs itself.
**Status:** pillar document, draft 1, 20 December 2026 (IST).
**Companion:** [02-product.md](02-product.md). Index: [00-index.md](00-index.md).

---

## 0. How to read this document

This document is careful on purpose. It separates three kinds of statements:

- **[Fact]**: something a cited source says, checked on 20 December 2026 unless noted. Vendor claims are labelled as vendor claims.
- **[Assumption]**: something we believe but have not verified. Each one is a candidate for the validation plan in section 12.
- **[Opinion]**: a judgement or recommendation. Reasonable people could disagree.

Sources are listed with URLs in section 16. Numbers that come from a vendor's marketing are marked as such and should not be used as evidence of market size.

Two limits on the inputs:
- The earlier PORD study and the earlier design write-up were not available as files while writing this. This document uses the conversation record of that work (the PORD review, the Divyam and Orchestra comparisons, and the India-specific design) as its starting point, and re-checks the key facts against current sources.
- Nothing here treats any past internship or employer as an advantage, a channel or a constraint.

---

## 1. The thesis

### 1.1 In one paragraph

**[Opinion]** Indian AI startups run many repeated, narrow AI tasks (classification, extraction, summarisation, support replies, voice-agent turns) on rented frontier models because that is the fastest way to ship and the safest default. As usage grows, the bill grows, and for products that serve Indian users in Hindi, Hinglish, regional languages and voice, token costs and quality problems are often worse than for English text. Open-weight models are now good enough, and cheap enough to run, that many of these tasks could run on a smaller model the startup owns, on modest hardware, inside the startup's own cloud or servers. The reason this rarely happens is not a lack of models. It is that nobody can easily prove that a cheaper or local model is good enough on the startup's own traffic, and nobody packages the result into something a small team can deploy and roll back safely. The company we want to build closes that gap: it captures a startup's real AI work, turns it into evals the startup trusts, tries the cheapest fix first, trains a small open model on the startup's own work only when that pays off, and hands over a deployable bundle that moves traffic gradually, with fallback and rollback, under the startup's approval. Over time it moves an increasing share of the startup's AI from rented APIs to models the startup owns and runs.

### 1.2 The thesis unpacked

The thesis has six parts. Each can fail on its own.

1. **The problem is real for a defined group. [Assumption]** Some Indian AI startups have repeated tasks, enough volume, and a bill large enough to care. Many others do not.
2. **Cheaper and local options are technically viable for many repeated tasks. [Assumption]** Open models, prompt fixes, and small models trained on task data can match a frontier model on narrow tasks. This is plausible, and vendors claim it, but it has to be measured per task.
3. **Proof is the bottleneck, not models. [Opinion]** Startups do not switch because they cannot cheaply show that quality holds, and because switching and operating models is work they do not want.
4. **Ownership and local control add value beyond cost. [Assumption]** Some startups and their customers care about data staying inside India or inside their own systems, about not depending on one provider, and about predictable costs. It is not known how many startups value this enough to take on operations.
5. **India changes the requirements enough to matter. [Opinion, partly supported]** Indian languages cost more tokens on many tokenizers, voice is a large share of Indian AI products, some sectors have data-location rules, and Indian startups are price-sensitive and often lack ML infrastructure engineers. These change what a good product must do, but they do not by themselves create a moat.
6. **A self-serve, local-first tool can serve this group better than current options. [Assumption]** Current Indian players focus mostly on routing, hosted inference, or enterprise self-hosting. Whether a startup-focused, ownership-focused tool is wanted is untested.

### 1.3 What "local" and "on-prem" mean here

**[Opinion]** For a startup, "local" will rarely mean a machine in an office. In this document, "local" means any of these, in order of likely frequency:

1. **Own cloud account in an Indian region:** the startup runs the model in its own AWS, GCP, Azure or Indian cloud account.
2. **Rented dedicated GPU:** one rented GPU, often shared across several small models.
3. **Customer-hosted:** for a startup selling to a bank, insurer or government body, the model runs inside that customer's environment.
4. **On-premises hardware:** a machine the startup or its customer physically controls, including air-gapped setups.

What matters in all four is the same: the startup holds the model files, controls where data is processed, and can move the model elsewhere.

---

## 2. The problem from first principles

### 2.1 Why companies rent frontier models

**[Opinion]** Renting is rational at the start, for reasons that have nothing to do with cost:

- **Speed.** A frontier API works in minutes, with no hardware, no serving stack and no ML engineer.
- **Quality default.** The best general model is the safest choice when a team does not know which tasks are easy.
- **No operations.** Scaling, uptime, upgrades and security are the provider's job.
- **Flexibility.** The product can change its prompts and tasks freely.
- **Small volume.** At low volume, per-token pricing costs less than any dedicated GPU.

A venture investor quoted by Mint makes the same point about stages: early-stage startups "pay per query through third-party" APIs, "avoiding hardware bills and scarce inference engineers" ([Mint, 2 Dec 2026](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)).

**[Fact]** YC's Winter 2027 request for startups, "Own Your Intelligence", describes the same starting point: "Today, nearly every company building with AI rents its intelligence" ([YC RFS](https://www.ycombinator.com/rfs)).

### 2.2 Why bills grow even when token prices fall

**[Fact]** Per-token prices have fallen sharply. OpenRouter's State of AI 2026 report, as reported by Crypto Briefing, says blended prices per million paid tokens fell 84 percent from early January 2026 (0.88 USD) to November 2026 (0.14 to 0.17 USD). The same report says open-weight models handled 78 percent of OpenRouter token volume by late November 2026, and that AI agents drove 79 percent of tokens in November 2026, up from 19 percent a year earlier ([Crypto Briefing, 15 Dec 2026](https://cryptobriefing.com/open-weight-ai-models-openrouter-tokens/)).

**[Fact]** Bills still rise for many companies because usage grows faster than prices fall. Mint quotes Neysa's chief product officer: "most AI startups' monthly API and compute bills are climbing... because the volume running on GPUs and overall token usage by AI startups are outrunning the price drops." Mint also reports that GPU rental rates rose 20 to 70 percent over the past year ([Mint, 2 Dec 2026](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)).

**[Fact]** Prices can also rise. Google's Gemini API pricing page lists scheduled doublings of input, output and caching rates for Gemini 3.8 Flash and 3.6 Flash from 1 January 2027 ([Yahoo Finance, 6 Nov 2026](https://finance.yahoo.com/technology/ai/articles/google-schedules-gemini-3-8-084343356.html)).

**[Opinion]** The growth drivers are structural:
- Agents make many model calls per task, so volume multiplies.
- Always-on agents run continuously. Scogo's CTO told Mint that 24/7 monitoring agents created costs not priced into earlier contracts.
- Long prompts, retrieval and tool definitions add input tokens to every call.
- Indian-language text can need more tokens per unit of content (section 8.1).
- Products add more AI features over time.

So the problem is not "tokens are expensive". It is "a growing share of a startup's costs is paid per call to a provider it does not control, for tasks that may not need that provider".

### 2.3 Why switching is hard

**[Opinion]** Even when a cheaper option exists, switching is costly for a startup:

1. **Unknown quality.** A cheaper model may be fine on average and bad on the cases that matter (a language, a customer type, a rare intent).
2. **No evals.** Many teams have no written definition of a good answer and no held-out test set.
3. **Integration differences.** Providers differ in APIs, tool calling, structured output and error behaviour. Divyam open-sourced a library just to translate between provider formats ([Divyam](https://divyam.ai/)).
4. **Operations.** Running a model needs GPUs, a serving stack, monitoring and upgrades.
5. **Risk.** A silent quality drop in production hurts users and customers.
6. **Inertia.** Divyam calls this "model inertia": "Most production systems haven't switched models in months" ([Divyam blog, 23 Mar 2026](https://www.divyam.ai/blog-listing)).

Orchestra's launch post (as Understudy) lists the same work: "training custom models requires an entire ML team to collect and clean traces, build evals, choose training data, fine-tune and reinforce models, test serving configurations, compare cost, latency, and quality, safely deploy or roll back the winner. For most companies, it's just too much to bother with." ([Launch YC: Understudy](https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud))

### 2.4 Why proof is the bottleneck

**[Opinion]** Every path away from a frontier model (a cheaper frontier model, an open model, routing, a trained small model, a local deployment) ends at the same question: "Is this good enough for our task, on our data, in our languages?" If the answer cannot be shown, the safe choice is to keep paying.

Proof has four parts:
- **Definition:** what a good answer is for this task.
- **Measurement:** a test set that represents real traffic, including languages and edge cases.
- **Comparison:** quality, cost and speed of each option, measured the same way.
- **Monitoring:** proof that quality stays good after the switch.

This is why the product is built around evals first, and why the eval methodology in the product document is central.

### 2.5 Why ownership and local control

**[Opinion]** Cost is one reason to move off rented APIs. Others:
- **Data location and control.** Some customers and sectors require or prefer data to stay in India or inside their own systems (section 8.3).
- **Independence.** A provider can raise prices, retire models or change terms. OpenAI stopped accepting new self-serve fine-tuning jobs on 15 December 2026 ([OpenTools, 11 Dec 2026](https://opentools.ai/news/openai-fine-tuning-api-shutdown-december-15-export-jobs-checkpoints-guide)).
- **Compounding.** A model trained on a startup's own work can improve as more work is done, while rented usage does not accumulate.
- **Predictability.** A fixed GPU cost can be easier to plan than a usage bill, but only at high enough utilisation.

**[Fact]** YC's "Own Your Intelligence" says: "We think more companies will want to own the models they rely on: improve them on their own data, run them where they choose, and decide for themselves when they change." It also says there is "a big gap between downloading an open model and owning intelligence that improves a business" ([YC RFS](https://www.ycombinator.com/rfs)). A separate Winter 2027 request asks for on-prem AI inside organisations that cannot send data to an API.

**[Assumption]** Startups value ownership less than large regulated enterprises do, because startups have fewer compliance duties and less capacity to operate models. This is one of the most important things to test.

---

## 3. Who has the problem

### 3.1 The core group: Indian AI-native startups with repeated tasks

**[Assumption]** The startups most likely to benefit share these traits:
- They sell a product where AI is central (support agents, voice agents, document processing, sales agents, vertical copilots).
- They have at least one repeated, narrow task with high volume.
- Their AI bill is large enough, relative to revenue or runway, to get attention.
- They serve Indian users, often in Hindi, Hinglish, regional languages or voice.
- They have engineers who can run a command-line tool, but no dedicated ML infrastructure team.
- They are roughly 5 to 50 people. This size range is a guess, not a measured segment.

### 3.2 Secondary groups

**[Assumption]**
- **Startups selling to regulated Indian customers** (banks, NBFCs, insurers, government). Their customers may ask where data is processed. The startup may need to offer a deployment inside the customer's environment.
- **Voice AI startups.** They run speech-to-text, a language model and text-to-speech, and face strong price pressure. Mint reports that voice AI rates "have halved from ₹7-10 per connected minute over the past 12-18 months" ([Mint](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)). Voice is a later scope for the product (see 02-product.md).

### 3.3 Who does not have the problem

**[Opinion]** These groups are poor fits, at least at first:
- **Low-volume startups and prototypes.** Their bill is small, and renting is cheaper than any GPU.
- **Teams whose tasks need frontier reasoning.** Hard, open-ended tasks (complex coding, multi-step research) are poor candidates for small models. YC itself expects companies to "keep renting frontier intelligence for their hardest problems".
- **Large enterprises with ML teams and procurement processes.** They may have the problem, but they buy through enterprise sales, compliance reviews and vendors with credentials. Sarvam, Gnani and Simplismart already target them.
- **Companies whose model cost is a small part of total cost.** For example, in some voice stacks speech and telephony costs can outweigh the language model. The saving from a cheaper model is then small.
- **Teams that cannot define quality.** If nobody can say what a good answer is, no eval can prove anything.

### 3.4 Evidence that some Indian companies already move to owned models

**[Fact, single example]** Mint reports that Arrowhead, a Bengaluru voice AI company, "replaced third-party APIs from ElevenLabs, OpenAI and Deepgram with its own fine-tuned open-source models", and its co-founder said the earlier cost per minute "was about 70% higher" than on its own hosted models ([Mint](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)). This shows the move is possible and can pay off for a company with the skills to do it. It does not show how many companies want help doing it.

**[Fact, vendor claim]** Orchestra's homepage quotes Cedar's CEO: "being able to fine tune and develop the experience to run evals and move to open source has been insanely helpful" ([Orchestra](https://orchestra.ai/)).

---

## 4. Why now

| Date | Event | Why it matters | Source |
| --- | --- | --- | --- |
| 2026 (YC S26) | Orchestra (earlier Understudy) launches as an inference cloud that captures traces, trains smaller models and deploys them when they beat the current model. | Shows the "own your models" loop is a funded category. | [YC profile](https://www.ycombinator.com/companies/orchestra) |
| 17 Nov 2026 | Sarvam opens Sarvam Token Factory to everyone: its own and open-weight models served from GPUs in India through one API, with on-premise deployment offered to enterprises. | India-hosted open-model inference is available, so our product does not need to host models. | [MarkTechPost](https://www.marktechpost.com/2026/11/17/sarvam-token-factory-india-inference-platform/) |
| 1 Dec 2026 | AWS Bedrock Gateway and smart routing enter gated preview; smart routing can run in shadow mode on live traffic to show projected savings before switching. | Clouds are adding routing and shadow evaluation as features. | [AWS](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/) |
| 2 Dec 2026 | Mint reports rising monthly AI bills for Indian startups despite falling token prices, and 20 to 70 percent GPU rental increases. | Cost pressure is real, but GPU costs also rose. | [Mint](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html) |
| 9 Dec 2026 | LiteLLM raises 24.7M USD and says it will move from tracking spend to reducing it, with auto-routing and evals. | Gateways are moving toward cost reduction and evaluation. | [SiliconANGLE](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/) |
| 15 Dec 2026 | OpenAI stops accepting new self-serve fine-tuning jobs. | Teams that fine-tuned hosted models lose that self-serve path, which may push some toward open models. **[Assumption]** | [OpenTools](https://opentools.ai/news/openai-fine-tuning-api-shutdown-december-15-export-jobs-checkpoints-guide) |
| 15 Nov 2026 | "The Indic Token Tax in 2026" measures tokenizer disparity for Indian languages. | Gives measured evidence that Indian languages can cost more tokens. | [arXiv 2611.13058](https://arxiv.org/html/2611.13058v2) |
| 1 Jan 2027 | Gemini Flash listed rates double. | Shows provider prices can move up. | [Yahoo Finance](https://finance.yahoo.com/technology/ai/articles/google-schedules-gemini-3-8-084343356.html) |
| 13 May 2027 | Most substantive DPDP Rules duties begin, including security safeguards and breach intimation; cross-border transfer rules start but depend on government notification. | Raises attention to how personal data is handled, though it does not by itself require local models. | [AttriEdge](https://attriedge.com/articles/dpdp-timeline-after-november-2026/) |
| Winter 2027 | YC publishes "Own Your Intelligence" and an on-prem AI request. | Signals investor interest in owned and on-prem models. | [YC RFS](https://www.ycombinator.com/rfs) |

**[Opinion]** The timing cuts both ways. Open models are good and cheap, and ownership is a recognised theme. But falling token prices reduce the cost pain, and big players are adding routing and evaluation. The window for a pure cost-saving product is narrowing. A product built on proof, ownership and local deployment has a better chance of staying relevant, but it is not guaranteed.

---

## 5. Market and demand evidence

### 5.1 What is verified

- **[Fact]** Indian AI startups report rising monthly compute and API bills despite falling token prices ([Mint](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)).
- **[Fact]** Equity funding for Indian AI-native startups rose to 1.9B USD in 2026 from 1.5B USD in 2025, while deal count fell to 99 from 205, according to Tracxn data cited by Mint (same source). This says nothing directly about AI spend.
- **[Fact]** Indian startups are building routing products. The Financial Express names Indierouter AI, Staqu Technologies and NthEye, and reports that Staqu has "more than 100 clients using its AI Model Router" and that Indierouter AI "has attracted about 150 developers" ([Financial Express, 21 Sep 2026](https://www.financialexpress.com/business/news/beyond-the-model-race-india-targets-the-switchboard/4343576/)).
- **[Fact, vendor claims]** Divyam lists Indian customers and savings: MakeMyTrip "63% cost reduction", PharmEasy "reduced LLM costs by 30%", Flebo "50% LLM cost savings", and Flash.co "+15% quality uplift, -30% cost savings" ([Divyam](https://divyam.ai/)).
- **[Fact]** Open-weight models dominate token volume on OpenRouter but closed models take most spending (about 71 percent), per the report described above ([Crypto Briefing](https://cryptobriefing.com/open-weight-ai-models-openrouter-tokens/)).

### 5.2 What is assumed

- **[Assumption]** There are enough Indian AI startups with repeated, high-volume tasks to support a company. No reliable count was found.
- **[Assumption]** A meaningful share of those startups would share traces or install a local tool.
- **[Assumption]** Startups want ownership and local control, not only a lower bill.
- **[Assumption]** Startups would pay a monthly fee for this. No willingness-to-pay data exists yet.

### 5.3 What we should not claim

- We do not have a market-size estimate. Earlier work on PORD used its own market-size assumptions; those are not reused here.
- Vendor savings figures are marketing and case studies, not independent measurements.
- Global OpenRouter trends may not match Indian usage.

---

## 6. Competition landscape

### 6.1 Summary table

| Player | What it does | Where it runs | Trains models the customer owns? | Startup or enterprise focus | Source |
| --- | --- | --- | --- | --- | --- |
| Orchestra (YC S26) | Gateway that captures traces; decision toolkit that builds evals; control plane where the customer approves changes; options include a smaller model or a trained open model. Also "Orchestra for Teams" for coding-agent spend. | Its cloud, the customer's cloud, or on-premise, per its launch post. | Yes, per its site: "Models we train for you are yours to keep." | Enterprise and product AI; US-oriented coding spend product. | [YC](https://www.ycombinator.com/companies/orchestra), [platform](https://orchestra.ai/platform), [teams](https://orchestra.ai/platform/team), [launch](https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud) |
| Divyam.AI | Tests models on the customer's data and routes each request to the lowest-cost model that meets quality standards; enterprise plans add custom evals and a custom selector. | Managed cloud "currently hosted in India", or self-hosted in the customer's AWS, Azure or GCP, including air-gapped with locally hosted models. | Not advertised on the current homepage. An older blog described a fine tuner (see 6.3). | Developers, institutions, enterprises. | [Divyam](https://divyam.ai/) |
| Sarvam | Token Factory serves Sarvam and open-weight models from GPUs in India; self-hosted speech and document models deploy in the customer's own AWS account. | India-hosted API; customer cloud; on-prem for enterprises. | Offers owned or self-hosted models rather than a training loop on customer traces. | Developers and enterprises. | [MarkTechPost](https://www.marktechpost.com/2026/11/17/sarvam-token-factory-india-inference-platform/), [Sarvam docs](https://docs.sarvam.ai/api/self-hosted/introduction) |
| Gnani | Enterprise voice and AI; says enterprises can own "domain-tuned models running inside the enterprise: secure, sovereign, on your own infrastructure". | Inside the enterprise. | Domain-tuned models, enterprise delivery. | Enterprise. | [Gnani](https://www.gnani.ai/about-us) |
| Simplismart | Software that optimises how models run on GPUs; offers deployment on its platform or in the customer's cloud or on-prem; provides fine-tuning tools. | Vendor platform, customer cloud, on-prem. | Fine-tuning tools available. | Companies with GPU serving needs; more than half of revenue from the US. | [TechCrunch, 27 Oct 2026](https://techcrunch.com/2026/10/27/nvidia-backs-indian-startup-helping-companies-run-ai-models-with-fewer-gpus/) |
| Munito AI (YC F26) | Open-model inference API with inference and storage in the EU; adding agent cloud features. | EU cloud or on-premises. | No training loop advertised. | European companies. | [YC](https://www.ycombinator.com/companies/munito-ai) |
| E2E Networks Blaze | API for open-weight models in Indian data centres, billed in INR. | Indian data centres. | No. | Developers and companies. | [E2E](https://www.e2enetworks.com/blaze) |
| AWS Bedrock Gateway and smart routing | Gateway for access, spend limits and monitoring; smart routing sends requests to best-fit models, with shadow mode. | AWS. | No. | AWS customers. | [AWS](https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/) |
| LiteLLM | Open-source, self-hostable gateway across 140+ providers; plans auto-routing and evals. | Self-hosted, including sovereign setups. | No. | Developers and enterprises. | [SiliconANGLE](https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/) |

### 6.2 Orchestra in more detail

**[Fact]** Orchestra's YC profile says it "capture[s] your AI work traces, train[s] smaller models, and automatically deploy[s] them (only when they outperform the expensive model you are currently paying for)" ([YC](https://www.ycombinator.com/companies/orchestra)). Its current homepage says "You approve every change" ([Orchestra](https://orchestra.ai/)). The earlier launch language said "automatically deploy"; the current site emphasises approval.

**[Fact]** The platform page describes three parts:
- Gateway: "Every AI request runs through it, with a record of what it cost and the work it produced", with model selection and routing, load balancing and fallback, traffic splits, and trace capture.
- Decisioning Toolkit: "Turns that work into evals and benchmarks".
- Control Plane: "Where you approve what changes".

It shows two outcomes: a smaller model ("Move the tasks that run as well on a smaller model") or a trained model ("Train an open model on your own traces: yours to keep"). In its walkthrough, training is skipped when "A smaller model already passes" ([Orchestra platform](https://orchestra.ai/platform)).

**[Fact]** Its launch post says customised models "are owned by you, and can run in our cloud, your cloud, or on-premise" ([Launch YC](https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud)).

**[Fact]** Orchestra publishes MIT-licensed agent tools ([GitHub](https://github.com/understudylabs/orchestra-agent-tools)).

**[Fact]** Pricing is described as "tied to the outcomes we deliver" ([Orchestra](https://orchestra.ai/)).

**[Opinion]** Orchestra is careful and eval-driven. It already supports customer-owned models and on-prem deployment. So "local" alone is not a difference from Orchestra. The difference has to come from who is served (Indian startups, self-serve), what is measured (Indian languages, code-mixed text, later voice), where the tool runs (local-first by default), and how results are packaged (deployable bundles for modest hardware).

### 6.3 Divyam in more detail

**[Fact]** Divyam says it "tests models on your own data and routes each request to the lowest-cost model that meets your quality standards". It supports shadow mode, drift monitoring, self-hosted deployment, and air-gapped deployment with locally hosted models. Standard pricing is "a flat 50% of the frontier model's rate" ([Divyam](https://divyam.ai/)).

**[Fact]** Earlier review of Divyam found an older blog post describing a fine tuner that trains on a customer's application patterns. The current homepage and blog listing do not feature fine-tuning. Whether Divyam offers this today is unconfirmed.

**[Opinion]** Divyam is the closest Indian competitor. It already covers routing, evals on customer data, India-hosted managed service and self-hosting. Its main output is a routing decision among existing models, not a model the customer owns and can take anywhere. If Divyam adds training and export, the gap narrows.

### 6.4 The gap

**[Opinion]** Putting the players together:

| Capability | Orchestra | Divyam | Sarvam | Gnani | Simplismart | Clouds and gateways |
| --- | --- | --- | --- | --- | --- | --- |
| Capture traces and build evals from own data | Yes | Yes (evals) | Not the focus | Not the focus | Not the focus | Partly (logs, shadow mode) |
| Cheapest fix first, including prompt changes | Yes | Routing | No | No | Serving optimisation | Routing |
| Train a small model the customer owns | Yes | Not advertised now | Offers own models | Domain-tuned enterprise models | Fine-tuning tools | Some hosted fine-tuning |
| Export a deployable bundle for modest hardware | Customer can run on-prem; export details unknown | Self-hosting of the router | Self-hosted speech and document models | Enterprise deployment | Deployment tooling | No |
| Indian language and code-mixed evals | Not advertised | Not advertised | Indian models and languages | Indian languages, voice | Not the focus | Not the focus |
| Local-first, self-serve for startups | Not the focus | Self-serve routing | API | Enterprise | Platform | Yes for gateways |

"Not advertised" means the public pages checked on 20 December 2026 did not show it. It does not prove the capability is absent.

The gap we would try to fill: **a self-serve, local-first tool for startups that proves, task by task, whether a cheaper or trained small model is good enough in Indian languages and code-mixed text, and hands over a deployable bundle the startup owns.**

**[Opinion]** This gap is narrow and could close. It is a starting position, not a moat. The durable advantage, if any, would come from eval quality on Indian tasks, a library of task recipes, and trust built with startups.

---

## 7. What to keep, add and drop from Orchestra

### 7.1 Keep
- Trace capture with cost and output recorded per request.
- Evals built from the customer's own definition of good.
- Cheapest fix first; train only when needed.
- Held-out evaluation before any switch.
- Gradual rollout, fallback and rollback.
- Customer approval of every change.
- Models owned by the customer.

### 7.2 Add for India and for startups
- Language and script detection, and quality and cost reported per language.
- Code-mixed (Hinglish) handling in evals.
- Indian open models as candidates (for example Sarvam models, which are Apache 2.0 on Hugging Face; see 02-product.md).
- Data-location records: where each candidate runs and where data goes.
- Small models and quantised formats suited to modest GPUs.
- Local-first operation: logs in, reports and bundles out, no required upload.
- Clear rupee cost reporting.

### 7.3 Drop, at least at first
- Coding-agent spend management for engineering teams.
- Enterprise sales motion and demo-led onboarding.
- Running GPUs or hosting models as a service.
- Reinforcement learning.
- Voice, until text tasks work (voice stays in the long-term vision).

---

## 8. India-specific factors

### 8.1 Languages and token costs

**[Fact]** "The Indic Token Tax in 2026" measured nine tokenizers on 25 Indian languages in FLORES-200 and on Hinglish pairs from PHINC. On GPT-4o's tokenizer, "the same content needs between 1.57 times (Hindi) and 5.01 times (Odia) the tokens of English". The paper also reports that on PHINC, "Hinglish parity is low on every tokenizer", because Latin-script Hinglish reuses English sub-words, and that Hinglish parity on GPT-4o's tokenizer is 1.28 ([arXiv 2611.13058v2](https://arxiv.org/html/2611.13058v2)).

**[Fact]** The same paper gives an illustrative estimate, using list prices from 5 November 2026, that a support bot with 100,000 chats a month on GPT-4o would cost about INR 56,640 in English and INR 102,829 in Marathi. The authors say these are estimates, not measured production costs, and that they did not measure answer quality.

**[Opinion]** Implications:
- Cost comparisons must count real tokens per language, not assume English token counts.
- Hinglish is not mainly a token-cost problem; it may be a quality problem. That needs testing.
- Indian models with Indic-aware tokenizers may be cheaper per task in Indian languages, but quality decides.

### 8.2 Voice

**[Fact]** Sarvam offers self-hosted speech-to-text (Saaras v3, "Indic-first ASR across 23 languages") and text-to-speech (Bulbul v3) that deploy in the customer's own AWS account, so "Your audio, documents, and transcripts never leave your infrastructure" ([Sarvam docs](https://docs.sarvam.ai/api/self-hosted/introduction)).

**[Opinion]** Voice adds components, latency limits and audio data handling. It is part of the ambitious vision but not the first version.

### 8.3 Data residency and privacy rules

**[Fact]** RBI's 2018 directive requires payment system data to be stored in India. Its FAQ says the directions apply to authorised payment system providers and banks, and to service providers and vendors engaged by them. It also says there is "no bar on processing of payment transactions outside India", but data must be brought back and stored only in India within the stated time ([RBI FAQ](https://rbi.org.in/scripts/FS_FAQs.aspx?Id=130)).

**[Fact]** IRDAI rules require insurers and intermediaries to maintain policy and claims records in data centres located in India, according to an ICLG briefing ([ICLG](https://iclg.com/briefing/data-localisation-in-the-indian-insurance-sector/)).

**[Fact]** Most substantive DPDP Rules duties, including security safeguards and breach intimation, begin on 13 May 2027. Cross-border transfer restrictions depend on government notification ([AttriEdge](https://attriedge.com/articles/dpdp-timeline-after-november-2026/)).

**[Opinion]** These rules apply mainly to regulated entities and their vendors, not to every startup. They create demand for local processing mostly through startups that sell to regulated customers. The product should record where data is processed, but should not claim that local models are required by law.

### 8.4 GPU cost and access

**[Fact]** Mint reports that renting an eight-chip H100 server on demand costs "₹379-596 an hour on most Indian managed GPU providers", and that an investor said early-stage startups use APIs, companies usually move to dedicated rented GPUs at "10-20 million" USD ARR, and owning chips "only makes sense past $50-100 million in ARR" ([Mint](https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html)).

**[Opinion]** Implications:
- Target small models that can share one modest GPU, and measure the break-even volume honestly.
- "Local" for startups will usually mean a rented GPU or their own cloud account.
- We should not buy or run GPUs ourselves.

### 8.5 The rupee

**[Fact]** The USD/INR reference rate was 92.23 on 20 December 2026, with a one-year range from 89.56 to 96.67 ([ExchangeRateTool](https://exchangeratetool.com/historical/usd-inr)).

**[Opinion]** Frontier APIs are priced in dollars, so rupee depreciation raises rupee costs. Reporting costs in rupees, and comparing them with rupee GPU prices, makes the decision clearer for Indian startups. It is a useful feature, not a differentiator.

---

## 9. Legal constraints (high level, not legal advice)

### 9.1 Lab terms on training from outputs

**[Fact]** OpenAI's Services Agreement (updated 1 December 2025, effective 1 January 2026) says the customer will not, "except for a Permitted Exception, use Output to develop artificial intelligence models that compete with OpenAI's products and services". The "Permitted Exception" covers models "primarily intended to categorize, classify, or organize data (e.g., embeddings or classifiers), if these models are not distributed or made commercially available to third parties", and fine-tuning OpenAI's own models ([OpenAI Services Agreement](https://openai.com/policies/services-agreement/)).

**[Fact]** Anthropic's Commercial Terms say the customer may not "access the Services to build a competing product or service, including to train competing AI models". They also say the customer owns its Outputs ([Anthropic Commercial Terms](https://www.anthropic.com/legal/commercial-terms)).

**[Opinion]** What this means for design:
- Training a small model on a frontier model's outputs is the legally sensitive path. Whether a task-specific internal model "competes" is a question for a lawyer.
- Lower-risk training sources: human-written answers, human corrections, the startup's own labels, synthetic data from open models whose licences allow it, and outputs of models whose terms allow training.
- Routing, prompt changes and evals that do not train on outputs are less sensitive.
- The product should record the source and licence of every training example, and warn when training data includes frontier-model outputs.

### 9.2 Open-model licences

**[Fact]** Hugging Face model metadata lists Apache 2.0 for Qwen3-4B, Qwen3-8B, Qwen3.5-4B, Qwen3.5-9B, sarvam-m, sarvam-30b and sarvam-105b. It lists the Gemma licence (gated) for gemma-3-4b-it and the Llama 3.1 licence (gated) for Llama-3.1-8B-Instruct (Hugging Face API, checked 20 December 2026: https://huggingface.co/api/models/Qwen/Qwen3.5-4B and similar).

**[Opinion]** Prefer permissive licences for models the startup will own and deploy. Record the base model licence in every bundle.

### 9.3 Customer data

**[Opinion]** Traces can contain personal data of the startup's users. If our tool runs locally and never receives the data, our exposure is lower. If we ever host or receive traces, we become a processor and DPDP duties and contracts matter. Local-first design is therefore also a legal simplification. Customer contracts may also restrict sharing logs with third parties.

---

## 10. Risks and counterarguments

| Risk or counterargument | Why it matters | Response or test |
| --- | --- | --- |
| Token prices keep falling, so savings shrink. | Cost pain weakens. | Position on proof, ownership and control, not only cost. Test whether non-cost reasons matter. |
| Startups do not want to operate models. | Ownership requires operations. | Offer bundles deployable on managed GPU services; measure interest. |
| Divyam or Orchestra add training and export. | Gap closes. | Move fast on eval quality for Indian tasks; validate demand early. |
| Clouds and gateways give routing and shadow evals away. | Basic routing becomes a feature. | Focus on owned models, bundles and language-specific evals. |
| Small models fail on Indian languages or code-mixed text. | Core technical bet fails. | Run the public benchmark early. |
| Training on frontier outputs conflicts with lab terms. | Legal risk for customers. | Track data provenance; prefer human and open-model data; get legal review. |
| Startups will not share logs or install tools. | No input, no product. | Support exported logs; keep everything local; test willingness. |
| GPU prices rose. | Local serving may not be cheaper. | Include GPU cost and utilisation in every report. |
| Evals are wrong. | A bad switch damages trust. | Human labels, held-out sets, gradual rollout. |
| Founder focus. | Priyansh is exploring several directions. | Use the validation plan with a time limit. |

**What would kill the thesis [Opinion]:**
1. On representative Indian startup tasks, trained small models and cheaper open models rarely match frontier quality.
2. Startups say they only want a lower bill and will not run or own models, and cheaper APIs or routers already give them that.
3. The work of building evals is too heavy for startups to adopt without a services team.
4. Competitors offer the same loop self-serve before we have users.

---

## 11. What we believe and what we must learn

| Belief | Type | Confidence |
| --- | --- | --- |
| AI bills are rising for many Indian AI startups. | Fact (reported) | Medium-high |
| Open models are much cheaper per token. | Fact (reported) | High |
| Small trained models can match frontier models on narrow tasks. | Assumption, vendor claims | Medium |
| Proof is the main blocker to switching. | Opinion | Medium |
| Indian startups value ownership and local control. | Assumption | Low |
| Indian language and voice needs make a local product meaningfully different. | Opinion | Low-medium |
| A self-serve local-first tool is preferred over a hosted service. | Assumption | Low |

---

## 12. Validation plan

### 12.1 Hypotheses and tests

| # | Hypothesis | How to test | Evidence that supports it | Evidence that changes the decision |
| --- | --- | --- | --- | --- |
| H1 | Some Indian AI startups have repeated, high-volume tasks on frontier models. | 15 to 20 conversations with startup CTOs or lead engineers; ask about tasks, volumes, models and bills. | Several describe repeated tasks and a bill they watch. | Most have low volume or varied tasks. |
| H2 | Proof, not models, blocks switching. | Ask what they tried, why they did or did not switch. | They cite uncertainty about quality or lack of evals. | They cite other reasons (no time, no pain, vendor contracts). |
| H3 | A small trained model can beat or match cheaper existing models on Indian-language tasks. | Public benchmark on a self-made Hinglish or Hindi task set: frontier vs cheaper open models vs trained small model. | Trained model matches frontier quality at lower cost and beats routing. | Routing or prompt fixes match it; training adds little. |
| H4 | Startups will share exported logs or run a local tool. | Offer a free local analysis on their logs during conversations. | Several run it or share exports. | None will, even locally. |
| H5 | Ownership or local control matters beyond cost. | Ask about customer requirements, data location, provider dependence. | Some name these as reasons. | Only cost matters, and cheaper APIs solve it. |
| H6 | Startups would pay for ongoing monitoring and retraining. | Ask about budget and pricing models after showing results. | Some propose a paid pilot. | Nobody sees ongoing value. |

The number of conversations (15 to 20) is a suggestion, not a rule.

### 12.2 Suggested order

1. Build the public benchmark (H3). It is cheap, uses no customer data, and tests the technical core.
2. Talk to startups (H1, H2, H5). Ask about past behaviour, not opinions about the idea.
3. Offer the local analysis (H4).
4. Test willingness to pay only after showing real results (H6).

### 12.3 Decision rule [Opinion]

After about 30 days, continue if H3 shows a real technical win on at least one task type and at least a few startups show the problem and willingness to try the tool. Reconsider the direction if the trained model adds little over routing, or if startups do not care about ownership and will not share data even locally.

---

## 13. Open questions

1. Which first task type is best: classification, extraction, summarisation, or support replies?
2. Which languages first: English, Hindi, Hinglish, or one regional language?
3. Is the first user a startup that wants lower cost, or one whose customers demand local deployment?
4. Should the tool be open source to earn trust, or closed?
5. What does "local-first" allow: optional hosted features, or none?
6. How should training data provenance be handled when traces contain frontier outputs?
7. What is the business model: free tool plus paid monitoring, flat monthly fee, or services?
8. Will voice be a second phase or a parallel track?

---

## 14. Glossary

- **Trace:** a recorded AI request and its response, with metadata such as cost, latency and model.
- **Task:** a repeated kind of AI work, such as "classify support ticket".
- **Eval:** a test that scores outputs against a definition of good.
- **Held-out set:** examples not used for training or tuning, used to judge fairly.
- **Candidate:** an option that could replace the current model for a task.
- **LoRA:** a fine-tuning method that trains a small add-on instead of all model weights.
- **Bundle:** a packaged model plus configuration that can be deployed.
- **Rollout:** moving live traffic to a candidate in stages.
- **Local-first:** data stays in the user's environment by default.

---

## 15. Summary

**[Opinion]** The problem is real but not universal. The core idea, proving and packaging a move from rented models to owned models, is sound and matches a recognised theme. The India angle adds real requirements but no guaranteed moat. The biggest unknowns are whether startups want ownership rather than just lower cost, and whether trained small models beat simpler fixes on Indian-language tasks. Both can be tested cheaply before building much.

---

## 16. Sources

- Orchestra, YC profile: https://www.ycombinator.com/companies/orchestra
- Orchestra homepage: https://orchestra.ai/
- Orchestra platform: https://orchestra.ai/platform
- Orchestra for Teams: https://orchestra.ai/platform/team
- Launch YC, Understudy: https://www.ycombinator.com/launches/SPb-understudy-the-self-optimizing-inference-cloud
- Orchestra agent tools: https://github.com/understudylabs/orchestra-agent-tools
- Divyam.AI: https://divyam.ai/
- Divyam.AI blog listing: https://www.divyam.ai/blog-listing
- Sarvam Token Factory, MarkTechPost, 17 Nov 2026: https://www.marktechpost.com/2026/11/17/sarvam-token-factory-india-inference-platform/
- Sarvam self-hosted deployments: https://docs.sarvam.ai/api/self-hosted/introduction
- Gnani: https://www.gnani.ai/about-us
- Simplismart Series B, TechCrunch, 27 Oct 2026: https://techcrunch.com/2026/10/27/nvidia-backs-indian-startup-helping-companies-run-ai-models-with-fewer-gpus/
- Munito AI, YC profile: https://www.ycombinator.com/companies/munito-ai
- E2E Networks Blaze: https://www.e2enetworks.com/blaze
- AWS Bedrock Gateway and smart routing, 1 Dec 2026: https://aws.amazon.com/about-aws/whats-new/2026/12/amazon-bedrock-gateway-smart-routing-gated-preview/
- LiteLLM funding, SiliconANGLE, 9 Dec 2026: https://siliconangle.com/2026/12/09/litellm-raises-24-7m-to-help-companies-control-ai-access-and-spending/
- Indian routing startups, Financial Express, 21 Sep 2026: https://www.financialexpress.com/business/news/beyond-the-model-race-india-targets-the-switchboard/4343576/
- Indian AI startup compute costs, Mint, 2 Dec 2026: https://www.livemint.com/ai/artificial-intelligence/indian-ai-startups-face-margin-squeeze-as-falling-token-costs-fail-to-curb-compute-bills-11796034263786.html
- OpenRouter State of AI 2026, Crypto Briefing, 15 Dec 2026: https://cryptobriefing.com/open-weight-ai-models-openrouter-tokens/
- Gemini Flash price increase, Yahoo Finance, 6 Nov 2026: https://finance.yahoo.com/technology/ai/articles/google-schedules-gemini-3-8-084343356.html
- OpenAI fine-tuning shutdown, OpenTools, 11 Dec 2026: https://opentools.ai/news/openai-fine-tuning-api-shutdown-december-15-export-jobs-checkpoints-guide
- YC Requests for Startups: https://www.ycombinator.com/rfs
- The Indic Token Tax in 2026, arXiv 2611.13058v2: https://arxiv.org/html/2611.13058v2
- RBI FAQ, storage of payment system data: https://rbi.org.in/scripts/FS_FAQs.aspx?Id=130
- IRDAI data localisation, ICLG: https://iclg.com/briefing/data-localisation-in-the-indian-insurance-sector/
- DPDP timeline, AttriEdge: https://attriedge.com/articles/dpdp-timeline-after-november-2026/
- USD/INR, ExchangeRateTool: https://exchangeratetool.com/historical/usd-inr
- OpenAI Services Agreement: https://openai.com/policies/services-agreement/
- Anthropic Commercial Terms: https://www.anthropic.com/legal/commercial-terms
- Hugging Face model metadata, for example: https://huggingface.co/Qwen/Qwen3.5-4B and https://huggingface.co/sarvamai/sarvam-30b
