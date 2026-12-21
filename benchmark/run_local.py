"""Run one local CPU model on the public held-out set."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pord.providers import extract_allowed_label  # noqa: E402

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
    parser.add_argument("--revision", required=True)
    parser.add_argument("--max-new-tokens", type=int, default=16)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--dtype", default="float32")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--loader", choices=["causal", "image-text"], default="causal")
    args = parser.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoModelForImageTextToText, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(
        args.model, revision=args.revision, trust_remote_code=args.trust_remote_code
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model_cls = AutoModelForImageTextToText if args.loader == "image-text" else AutoModelForCausalLM
    model = model_cls.from_pretrained(
        args.model,
        revision=args.revision,
        dtype=getattr(torch, args.dtype),
        trust_remote_code=args.trust_remote_code,
    )
    model.eval()

    out_path = ROOT / "benchmark" / "outputs" / f"{args.id}.jsonl"
    done = set()
    if out_path.exists():
        with out_path.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    done.add(json.loads(line)["trace_id"])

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
            if getattr(tokenizer, "chat_template", None):
                try:
                    prompt = tokenizer.apply_chat_template(
                        messages,
                        tokenize=False,
                        add_generation_prompt=True,
                        enable_thinking=False,
                    )
                except TypeError:
                    prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            else:
                prompt = SYSTEM_PROMPT + "\n" + row["text"]
            encoded = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
            started = time.perf_counter()
            with torch.no_grad():
                generated = model.generate(
                    **encoded,
                    max_new_tokens=args.max_new_tokens,
                    do_sample=False,
                    pad_token_id=tokenizer.pad_token_id,
                )
            latency_ms = (time.perf_counter() - started) * 1000
            new_tokens = generated[0][encoded["input_ids"].shape[1] :]
            raw = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
            record = {
                "trace_id": row["id"],
                "output": extract_allowed_label(raw, ALLOWED),
                "raw_output": raw,
                "latency_ms": latency_ms,
                "input_tokens": int(encoded["input_ids"].shape[1]),
                "output_tokens": int(new_tokens.shape[0]),
            }
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            written += 1
            print(f"{args.id}: {len(done) + written}/{len(rows)}", flush=True)
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
