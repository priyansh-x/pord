"""Download MASSIVE 1.1 and write Pord import files for English and Hindi intent.

Source: Amazon MASSIVE 1.1, CC BY 4.0 (https://github.com/alexa/massive, NOTICE.md).
Rows are human-localised from SLURP. Labels are the published intent annotations.
Writes data/logs.jsonl and data/labels.csv. data/ stays out of git.
Trace ids are "<locale>-<id>", matching lab/COLAB-RUNBOOK.md.
"""
import csv, hashlib, json, sys, tarfile, urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from pord.split import assign_groups

URL = "https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.1.tar.gz"
MD5 = "1d84200c8322aa30a2c5d2125869085d"
HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
LANG = {"en-US": "en", "hi-IN": "hi"}
SPLIT = {"train": "train", "dev": "validation", "test": "test"}


def main() -> None:
    DATA.mkdir(exist_ok=True)
    tgz = DATA / "massive-1.1.tar.gz"
    if not tgz.exists():
        urllib.request.urlretrieve(URL, tgz)
    if hashlib.md5(tgz.read_bytes()).hexdigest() != MD5:
        raise SystemExit("MD5 mismatch")
    rows = []
    with tarfile.open(tgz) as tar:
        for loc in LANG:
            for line in tar.extractfile(f"1.1/data/{loc}.jsonl"):
                r = json.loads(line)
                rows.append({"id": f"{loc}-{r['id']}", "text": r["utt"], "intent": r["intent"],
                             "language": LANG[loc], "published_split": SPLIT[r["partition"]],
                             "scenario": r["scenario"], "source": "massive-1.1", "model": "human-label",
                             "provider": "public-dataset", "route": "intent"})
    rows, dropped = drop_split_leaks(rows)
    (HERE / "dropped.json").write_text(json.dumps(dropped, indent=1) + "\n", encoding="utf-8")
    print(f"Dropped {len(dropped)} train or validation near-duplicates of a later split")
    with open(DATA / "logs.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(DATA / "labels.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["trace_id", "value"]); w.writeheader()
        for r in rows:
            w.writerow({"trace_id": r["id"], "value": r["intent"]})
    print(f"Wrote {len(rows)} rows")


def drop_split_leaks(rows):
    """Keep every test row. Drop earlier-split rows that near-duplicate a later split (pord's grouping)."""
    traces = [{"id": r["id"], "input_messages": [{"role": "user", "content": r["text"]}]} for r in rows]
    groups = assign_groups(traces)
    by_group = {}
    for r in rows:
        by_group.setdefault(groups[r["id"]], []).append(r)
    rank = {"train": 0, "validation": 1, "test": 2}
    dropped = []
    for members in by_group.values():
        splits = {m["published_split"] for m in members}
        if len(splits) < 2:
            continue
        latest = max(splits, key=rank.get)
        dropped += [{"id": m["id"], "published_split": m["published_split"], "kept_split": latest}
                    for m in members if m["published_split"] != latest]
    ids = {d["id"] for d in dropped}
    return [r for r in rows if r["id"] not in ids], dropped


if __name__ == "__main__":
    main()
