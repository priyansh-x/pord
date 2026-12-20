"""Download the public Hinglish support-intent set and write pord import files.

Source: Sachin-099/hinglish-support-intents-india on Hugging Face.
Licence: CC BY 4.0. The dataset card says every row is synthetic.
This is a public practice set. It is not a startup's own logs.
"""

from __future__ import annotations

import csv
import json
import urllib.request
from pathlib import Path

DATASET = "Sachin-099/hinglish-support-intents-india"
INTENTS = [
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
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    rows = []
    for split in ("train", "validation", "test"):
        rows.extend(_split_rows(split))
    logs = DATA / "logs.jsonl"
    labels = DATA / "labels.csv"
    with logs.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(_log_row(row), ensure_ascii=False) + "\n")
    with labels.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["trace_id", "value"])
        writer.writeheader()
        for row in rows:
            writer.writerow({"trace_id": row["id"], "value": INTENTS[int(row["intent"])]})
    print(f"Wrote {len(rows)} synthetic public rows to {DATA}")


def _split_rows(split: str) -> list[dict]:
    rows = []
    offset = 0
    while True:
        url = (
            "https://datasets-server.huggingface.co/rows"
            f"?dataset={DATASET}&config=default&split={split}&offset={offset}&length=100"
        )
        with urllib.request.urlopen(url, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
        batch = payload.get("rows") or []
        if not batch:
            break
        for item in batch:
            row = dict(item["row"])
            row["published_split"] = split
            rows.append(row)
        offset += len(batch)
        if offset >= int(payload.get("num_rows_total") or 0):
            break
    return rows


def _log_row(row: dict) -> dict:
    intent = INTENTS[int(row["intent"])]
    return {
        "id": row["id"],
        "scenario_id": row["scenario_id"],
        "text": row["text"],
        "intent": intent,
        "published_split": row["published_split"],
        "domain": row.get("domain"),
        "source": "synthetic_generated",
        "model": "human-label",
        "provider": "public-dataset",
        "route": "support-intent",
    }


if __name__ == "__main__":
    main()
