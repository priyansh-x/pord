# Decision log

Working defaults for the first build. Each one can be reopened.

## D1. Product name

**Decision:** The product and CLI are named `pord`.

**Why:** The repository is `pord`. Earlier documents used placeholder names.

## D2. First task and languages

**Decision:** Version 0 is built around one text task at a time. The example and the first benchmark design use ticket classification in English, Hindi, and Hinglish.

**Why:** Classification can be scored with exact checks, so the first proof does not depend on a model judge.

## D3. Local-first

**Decision:** Version 0 has no account, no upload, and no telemetry. Network calls happen only when a candidate or judge is explicitly configured to use an endpoint.

## D4. Rollout proxy

**Decision:** Version 0 includes a local proxy for shadow mode, staged traffic, fallback, and rollback. A person records approval before each stage. The proxy does not change a stage on its own.

**Why:** The offline loop can already export a bundle. The proxy lets a team try that bundle without a one-step cutover.

## D5. Training-data policy

**Decision:** Default policy is `warn`. Training on frontier-model outputs requires `--confirm-frontier-training`. Policy `block` refuses that training. Pord does not claim the training is legally safe.

## D6. Pass rule defaults

**Decision:** A candidate must stay within 2 percentage points of the baseline overall and for each language with at least 20 held-out examples, meet every must-pass check at least as well as the baseline within that tolerance, and cost less per 1,000 requests. If `eval.yaml` sets `max_latency_p95_ms`, p95 latency must also stay within that limit. These numbers are starting defaults, not measured standards.

## D7. Language detection

**Decision:** Version 0 uses a local script-and-marker heuristic and records the method and confidence on every trace. It is not treated as validated on real startup logs.

## D8. Example prices

**Decision:** Reports use the editable table in `prices/default.yaml`. The numbers are defaults for the tool, and a real decision needs the startup's own prices. A self-hosted decision cost uses that table unless the run sets `cost_basis: measured` and the latency was measured on the serving hardware, or the operator records a serving quote with `pord serving-cost`. Sequential latency is also shown as a note, with the GPU hourly price that would match the baseline. A candidate may record measured throughput. That figure replaces the decision cost only when the hardware and price are recorded as the startup's own serving setup. A Colab or Kaggle batched pass stays a note. A missing throughput value is named, and the existing cost basis stays.

## D9. Switch gates

**Decision:** A commercial switch requires a licence that allows commercial use. If task labels came from a model, a switch waits until a human sample of at least 20 labels agrees at least 90 percent. Synthetic rows are reported as a practice set.

## D10. Published language labels

**Decision:** If an imported row supplies a language, pord keeps that language and records the method named in the mapping. Otherwise it uses heuristic-v0. The SentiMix example uses the dataset's word-level Hindi and English tags, because romanised Hinglish is often missed by the marker list.
