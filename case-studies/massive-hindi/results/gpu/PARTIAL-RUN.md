# Partial MASSIVE Hindi GPU run: 3 of 8 jobs

These files come from the Colab run on a Colab-hosted Tesla T4, not a local machine. The run stopped at about 3:20 PM IST on 21 December 2026, when job 4, qwen3-8b-4bit-constrained, ran out of GPU memory.

Finished, each with all 5,948 test rows (2,974 en-US and 2,974 hi-IN):
- qwen3-4b
- qwen3-4b-constrained
- qwen3-8b-4bit

Not finished:
- qwen3-8b-4bit-constrained: wrote its frozen config but no output file. Do not use it.
- qwen3-4b-lora, qwen3-4b-lora-constrained, qwen3-8b-qlora, qwen3-8b-qlora-constrained: not started.

Each finished job has latency_ms on 600 rows only (300 en-US and 300 hi-IN).
MASSIVE is a public dataset. A result here is a practice-set result, not a decision about a real startup's traffic.
