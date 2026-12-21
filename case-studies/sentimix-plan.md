# Plan: SentiMix Hinglish sentiment case study

Status on 21 December 2026: **not ready to publish.** There is no baseline run, so there is no decision yet. Nothing was run for this plan.

## The task

Classify the sentiment of a Hinglish tweet as `positive`, `negative` or `neutral`. **[Fact]** (`examples/sentimix-hinglish/eval.yaml`)

- Dataset: SemEval-2020 Task 9, Hinglish release, [Zenodo 10.5281/zenodo.3974927](https://doi.org/10.5281/zenodo.3974927). Licence CC BY 4.0. **[Fact]** (`examples/sentimix-hinglish/ATTRIBUTION.md`)
- Rows are real public tweets. People labelled them, and a tweet was kept only when two annotators agreed. **[Fact]** (`ATTRIBUTION.md`)
- Held-out set: the published test split, 3,000 tweets. Handles are replaced with `@user`. **[Fact]** (`docs/benchmark.md`, `ATTRIBUTION.md`)
- Language labels come from the dataset's word-level Hindi and English tags, not heuristic-v0. **[Fact]** (`mapping.yaml`, `docs/decisions.md` D10)
- A public research set of tweets is not a startup's support logs. A result here is not a decision about any company's traffic.

## Results that exist

Candidate scores on the 3,000 held-out tweets, as recorded in `docs/benchmark.md`:

| Candidate | Quality | Must-pass | Where it ran |
| --- | --- | --- | --- |
| sentiment word rules | 0.597 | 0.462 | locally (rule code) |
| Qwen2.5-0.5B-Instruct | 0.614 | 0.485 | not recorded |
| Qwen2.5-1.5B-Instruct | 0.674 | 0.566 | not recorded |

**Caveat [Fact]:** these numbers appear only in `docs/benchmark.md`. No results file (report, recommendation, provenance or prediction outputs) for SentiMix is checked in, so they cannot yet be traced to a saved run. No intervals, per-language results, costs or latencies are recorded for them.

## Results that are missing

1. **Baseline.** `gemini-3.5-flash-lite`, hosted by Google, free tier, as a stand-in for a frontier model (`frontier.yaml`). The free quota is 500 requests a day and the held-out set needs 3,000, so the full baseline needs about six daily quota windows. The quota resets at midnight Pacific time. (`ATTRIBUTION.md`, `docs/benchmark.md`) A partial baseline cannot support a decision, and a partial sample is never a pass.
2. **sarvam-1.** Listed in `candidates.yaml` with no recorded score. Its licence (Sarvam AI Research License) blocks a commercial switch whatever it scores.
3. **Saved run files** for the three scored candidates, so each number can be cited.
4. **Stronger candidates.** No Qwen3 or trained run exists for this task. Training is only justified if the cheaper options miss (`docs/benchmark.md`, "What to compare").
5. **Cost and latency** for every row, with the cost basis stated.

## A pass-rule problem to resolve before publishing

Word-level tags mark 2,999 of the 3,000 held-out tweets as Hinglish (`docs/benchmark.md`). English and Hindi will each have far fewer than 20 held-out examples, so Pord reports them as insufficient. The case study can judge Hinglish only. It must say so plainly and must not claim English or Hindi parity. **[Opinion]** This is still a valid case study, but its headline has to say "Hinglish only".

## What is needed before it becomes a case study

1. Run the full held-out baseline across quota windows. Confirm n = 3,000 in the report with no failed or skipped rows.
2. Re-run or re-import the candidates so `report.md`, `recommendation.json` and `provenance.yaml` exist under `examples/sentimix-hinglish/results/`.
3. Record where each candidate ran: local CPU, Colab GPU (name the GPU), or hosted.
4. Record latency per request if speed will be shown, and state the cost basis (default table, serving quote, or measured).
5. Write the page from `TEMPLATE.md`, verdict first, with the Hinglish-only scope, the untuned free-tier baseline, and the full table including failures.
6. Pick one held-out tweet as the example and quote it with `@user` masking intact, citing CC BY 4.0 and the SemEval-2020 Task 9 authors.

Who runs steps 1 to 4 is a decision for the project owner. They change files outside `case-studies/` and use the Gemini free quota.
