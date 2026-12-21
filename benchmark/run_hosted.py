"""Score one hosted model on the public held-out set and save per-example outputs."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pord.providers import ProviderError, _openai_compatible, extract_allowed_label  # noqa: E402
from pord.secrets import load_secrets  # noqa: E402

SYSTEM_PROMPT = (
    "Classify the customer support message. Reply with exactly one of these labels and nothing else: "
    "payment_failed, refund_status, order_delay, wrong_or_damaged_item, cancel_order, login_issue, "
    "kyc_verification, network_or_recharge_issue, billing_dispute, feedback_or_other."
)
ALLOWED = [
    "payment_failed",
    "refund_status",
    "order_delay",
    "wrong_or_damaged_item",
    "cancel_order",
    "login_issue",
    "kyc_verification",
    "network_or_recharge_issue",
    "billing_dispute",
    "feedback_or_other",
]


def heldout_rows() -> list[dict]:
    path = ROOT / "examples" / "hinglish-support" / "data" / "logs.jsonl"
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("published_split") == "test":
                rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default="https://generativelanguage.googleapis.com/v1beta/openai")
    parser.add_argument("--api-key-env", default="GEMINI_API_KEY")
    parser.add_argument("--max-tokens", type=int, default=16)
    parser.add_argument("--min-interval-s", type=float, default=2.1)
    parser.add_argument("--reasoning-effort", default="")
    parser.add_argument("--timeout-s", type=float, default=90)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    load_secrets(ROOT)
    if not os.environ.get(args.api_key_env):
        print(f"Missing {args.api_key_env}. Hosted run not started.")
        return 2

    out_path = ROOT / "benchmark" / "outputs" / f"{args.id}.jsonl"
    done = set()
    if out_path.exists():
        with out_path.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    done.add(json.loads(line)["trace_id"])

    candidate = {
        "provider": "openai_compatible",
        "base_url": args.base_url,
        "model": args.model,
        "api_key_env": args.api_key_env,
        "temperature": 0,
        "max_tokens": args.max_tokens,
        "system_prompt": SYSTEM_PROMPT,
        "allowed_values": ALLOWED,
        "min_interval_s": args.min_interval_s,
        "retries": 12,
        "timeout_s": args.timeout_s,
    }
    if args.reasoning_effort:
        candidate["reasoning_effort"] = args.reasoning_effort
    rows = heldout_rows()
    if args.limit:
        rows = rows[: args.limit]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with out_path.open("a", encoding="utf-8") as handle:
        for row in rows:
            if row["id"] in done:
                continue
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": row["text"]},
            ]
            started = time.perf_counter()
            generated = None
            last_error = ""
            for attempt in range(4):
                try:
                    generated = _openai_compatible(candidate, messages)
                    break
                except (ProviderError, TimeoutError) as exc:
                    last_error = str(exc)
                    if "per day" in last_error.lower() or attempt == 3:
                        print(last_error)
                        return 3
                    time.sleep(min(30, 2 ** attempt))
            if generated is None:
                print(last_error or "Hosted call failed")
                return 3
            latency_ms = (time.perf_counter() - started) * 1000
            if args.min_interval_s > 0:
                time.sleep(args.min_interval_s)
            raw = generated["output"]
            record = {
                "trace_id": row["id"],
                "output": extract_allowed_label(raw, ALLOWED),
                "raw_output": raw,
                "latency_ms": latency_ms,
            }
            if generated.get("input_tokens") is not None:
                record["input_tokens"] = generated["input_tokens"]
            if generated.get("output_tokens") is not None:
                record["output_tokens"] = generated["output_tokens"]
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            written += 1
            print(f"{args.id}: {len(done) + written}/{len(rows)}", flush=True)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
