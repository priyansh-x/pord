"""Download the SentiMix Hinglish tweets and write pord import files.

Source: SemEval-2020 Task 9, Zenodo DOI 10.5281/zenodo.3974927.
Licence: CC BY 4.0.
Rows are real public tweets. Labels are human sentiment labels.

The working copy replaces @handles with @user. The published test split stays
held out. A train or validation tweet is dropped when its text is a near
duplicate of a tweet in a later split, so the held-out text is not also used
for training or prompt checks.
"""

from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
import zipfile
from pathlib import Path

from pord.split import assign_groups

URL = "https://zenodo.org/records/3974927/files/Semeval_2020_task9_data.zip?download=1"
MD5 = "4d93553c213b3a966b6d55b7a7c03be7"
LABELS = {"positive", "negative", "neutral"}
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RAW = DATA / "raw"


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    archive = _download()
    folder = _extract(archive)
    rows = []
    rows.extend(_read_labeled(folder / "Hinglish_train_14k_split_conll.txt", "train"))
    rows.extend(_read_labeled(folder / "Hinglish_dev_3k_split_conll.txt", "validation"))
    rows.extend(_read_test(folder / "Hinglish_test_unalbelled_conll_updated.txt", folder / "Hinglish_test_labels.txt"))
    kept, dropped = drop_split_leaks(rows)
    logs = DATA / "logs.jsonl"
    labels = DATA / "labels.csv"
    with logs.open("w", encoding="utf-8") as handle:
        for row in kept:
            handle.write(json.dumps(_log_row(row), ensure_ascii=False) + "\n")
    with labels.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["trace_id", "value"])
        writer.writeheader()
        for row in kept:
            writer.writerow({"trace_id": row["id"], "value": row["sentiment"]})
    (DATA / "dropped.json").write_text(json.dumps(dropped, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(kept)} SentiMix rows to {DATA}. Dropped {len(dropped)} train or validation near-duplicates.")


def drop_split_leaks(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    """Keep every held-out tweet. Drop earlier-split tweets that near-duplicate a later split."""
    traces = [
        {
            "id": row["id"],
            "input_messages": [{"role": "user", "content": row["text"]}],
        }
        for row in rows
    ]
    groups = assign_groups(traces)
    by_group: dict[str, list[dict]] = {}
    for row in rows:
        by_group.setdefault(groups[row["id"]], []).append(row)
    rank = {"train": 0, "validation": 1, "test": 2}
    drop_ids = set()
    dropped = []
    for members in by_group.values():
        splits = {member["published_split"] for member in members}
        if len(splits) < 2:
            continue
        latest = max(splits, key=lambda name: rank[name])
        for member in members:
            if member["published_split"] == latest:
                continue
            drop_ids.add(member["id"])
            dropped.append(
                {
                    "id": member["id"],
                    "published_split": member["published_split"],
                    "kept_split": latest,
                    "reason": "near-duplicate of a tweet in a later published split",
                }
            )
    kept = [row for row in rows if row["id"] not in drop_ids]
    return kept, dropped


def parse_conll(text: str, labeled: bool) -> list[dict]:
    rows = []
    uid = None
    label = None
    tokens: list[str] = []
    langs: list[str] = []

    def flush() -> None:
        if uid is None:
            return
        rows.append(
            {
                "uid": uid,
                "sentiment": label,
                "text": redact_handles(" ".join(tokens)),
                "language": tweet_language(langs),
            }
        )

    for line in text.splitlines():
        if line.startswith("meta\t"):
            flush()
            parts = line.split("\t")
            uid = parts[1]
            label = parts[2] if labeled and len(parts) > 2 else None
            tokens = []
            langs = []
            continue
        if not line.strip() or uid is None:
            continue
        parts = line.split("\t")
        tokens.append(parts[0])
        if len(parts) > 1:
            langs.append(parts[1])
    flush()
    return rows


def tweet_language(langs: list[str]) -> str:
    tags = set(langs)
    hindi = "Hin" in tags
    english = "Eng" in tags
    if hindi and english:
        return "hinglish"
    if hindi:
        return "hi"
    if english:
        return "en"
    return "unknown"


def redact_handles(text: str) -> str:
    parts = text.split()
    cleaned = []
    index = 0
    while index < len(parts):
        token = parts[index]
        if token == "@" and index + 1 < len(parts):
            cleaned.append("@user")
            index += 2
            continue
        if token.startswith("@") and len(token) > 1:
            cleaned.append("@user")
            index += 1
            continue
        cleaned.append(token)
        index += 1
    return " ".join(cleaned)


def _download() -> Path:
    RAW.mkdir(parents=True, exist_ok=True)
    archive = RAW / "Semeval_2020_task9_data.zip"
    if not archive.exists() or _md5(archive) != MD5:
        urllib.request.urlretrieve(URL, archive)
    digest = _md5(archive)
    if digest != MD5:
        raise SystemExit(f"SentiMix zip checksum {digest} does not match {MD5}")
    return archive


def _extract(archive: Path) -> Path:
    with zipfile.ZipFile(archive) as zipped:
        zipped.extractall(RAW)
    folder = RAW / "Semeval_2020_task9_data" / "Hinglish"
    if not folder.exists():
        raise SystemExit(f"Expected Hinglish files in {folder}")
    return folder


def _read_labeled(path: Path, split: str) -> list[dict]:
    rows = []
    for item in parse_conll(path.read_text(encoding="utf-8"), labeled=True):
        if item["sentiment"] not in LABELS:
            raise SystemExit(f"{path.name} tweet {item['uid']} has no sentiment label")
        rows.append(_row(item, split))
    return rows


def _read_test(tweets: Path, labels_path: Path) -> list[dict]:
    labels = {}
    with labels_path.open(encoding="utf-8", newline="") as handle:
        for item in csv.DictReader(handle):
            labels[item["Uid"]] = item["Sentiment"]
    rows = []
    for item in parse_conll(tweets.read_text(encoding="utf-8"), labeled=False):
        sentiment = labels.get(item["uid"])
        if sentiment not in LABELS:
            raise SystemExit(f"Test tweet {item['uid']} has no sentiment label")
        item["sentiment"] = sentiment
        rows.append(_row(item, "test"))
    if len(rows) != len(labels):
        raise SystemExit("Test tweets and test labels do not cover the same ids")
    return rows


def _row(item: dict, split: str) -> dict:
    return {
        "id": f"{split}-{item['uid']}",
        "uid": item["uid"],
        "text": item["text"],
        "sentiment": item["sentiment"],
        "language": item["language"],
        "published_split": split,
    }


def _log_row(row: dict) -> dict:
    return {
        "id": row["id"],
        "text": row["text"],
        "sentiment": row["sentiment"],
        "language": row["language"],
        "published_split": row["published_split"],
        "source": "sentimix-2020-hinglish",
        "model": "human-label",
        "provider": "public-dataset",
        "route": "sentiment",
    }


def _md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    main()
