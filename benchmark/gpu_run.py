"""Generate held-out outputs on a Colab or Kaggle GPU.

This script does not run here. It needs a browser sign-in and a GPU notebook.
Copy the public logs, this file, and the roster prompt into the notebook.
Save the JSONL and bring it back with benchmark/score.py.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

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


def extract_allowed_label(output: str) -> str:
    text = (output or "").strip()
    lowered = text.lower().strip("`\"' ")
    for value in ALLOWED:
        if lowered == value.lower():
            return value
    hits = [value for value in ALLOWED if value.lower() in lowered]
    if len(hits) == 1:
        return hits[0]
    return text


def chat_prompt(tokenizer, messages: list[dict[str, str]]) -> str:
    if not getattr(tokenizer, "chat_template", None):
        return SYSTEM_PROMPT + "\n" + messages[-1]["content"]
    try:
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
            enable_thinking=False,
        )
    except TypeError:
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--logs", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--adapter")
    parser.add_argument("--max-new-tokens", type=int, default=16)
    args = parser.parse_args()

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(args.model, revision=args.revision)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    load_kwargs = {"revision": args.revision}
    if args.load_in_4bit:
        load_kwargs["load_in_4bit"] = True
    else:
        load_kwargs["dtype"] = torch.float16
    model = AutoModelForCausalLM.from_pretrained(args.model, **load_kwargs)
    if args.adapter:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    rows = []
    with Path(args.logs).open(encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("published_split") == "test":
                rows.append(row)

    out = Path(args.out)
    done = set()
    if out.exists():
        with out.open(encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    done.add(json.loads(line)["trace_id"])

    with out.open("a", encoding="utf-8") as handle:
        written = 0
        for row in rows:
            if row["id"] in done:
                continue
            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": row["text"]},
            ]
            prompt = chat_prompt(tokenizer, messages)
            encoded = tokenizer(prompt, return_tensors="pt").to(model.device)
            started = time.perf_counter()
            with torch.no_grad():
                generated = model.generate(
                    **encoded,
                    max_new_tokens=args.max_new_tokens,
                    do_sample=False,
                    pad_token_id=tokenizer.pad_token_id,
                )
            if torch.cuda.is_available():
                torch.cuda.synchronize()
            latency_ms = (time.perf_counter() - started) * 1000
            new_tokens = generated[0][encoded["input_ids"].shape[1] :]
            raw = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
            handle.write(
                json.dumps(
                    {
                        "trace_id": row["id"],
                        "output": extract_allowed_label(raw),
                        "raw_output": raw,
                        "latency_ms": latency_ms,
                        "input_tokens": int(encoded["input_ids"].shape[1]),
                        "output_tokens": int(new_tokens.shape[0]),
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
            handle.flush()
            written += 1
            print(f"{len(done) + written}/{len(rows)}", flush=True)


if __name__ == "__main__":
    main()
