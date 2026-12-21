"""CPU rung: multilingual-e5-small sentence embeddings + logistic regression (E1).

One shared model for English and Hindi. C chosen on the leak-filtered dev split; test scored once.
Usage: python3 massive_embed.py <pord logs.jsonl> <out-dir>
Model: intfloat/multilingual-e5-small (MIT licence, Hugging Face metadata).
"""
import json, os, platform, sys, time
from pathlib import Path
import numpy as np, torch
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression

torch.set_num_threads(os.cpu_count())
LOGS, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
NAME = "intfloat/multilingual-e5-small"
rows = [json.loads(l) for l in open(LOGS, encoding="utf-8")]
part = {p: [r for r in rows if r["published_split"] == p] for p in ("train", "validation", "test")}
model = SentenceTransformer(NAME, device="cpu")
def emb(rs): return model.encode(["query: " + r["text"] for r in rs], batch_size=128, normalize_embeddings=True)
t0 = time.perf_counter(); Xtr = emb(part["train"]); embed_train_s = time.perf_counter() - t0
Xdv = emb(part["validation"])
ytr = np.array([r["intent"] for r in part["train"]]); ydv = np.array([r["intent"] for r in part["validation"]])
dev = {}
for C in [3, 10, 30, 100]:
    dev[C] = float((LogisticRegression(C=C, max_iter=4000).fit(Xtr, ytr).predict(Xdv) == ydv).mean())
best = max(dev, key=dev.get)
clf = LogisticRegression(C=best, max_iter=4000).fit(Xtr, ytr)
test = part["test"]
t0 = time.perf_counter(); Xte = emb(test); pred = clf.predict(Xte); batch_s = time.perf_counter() - t0
lat = {}
for r in test[:300] + [r for r in test if r["language"] == "hi"][:300]:
    s = time.perf_counter(); clf.predict(model.encode(["query: " + r["text"]], normalize_embeddings=True))
    lat[r["id"]] = round((time.perf_counter() - s) * 1000, 3)
with open(OUT / "e5-small-lr.jsonl", "w", encoding="utf-8") as f:
    for r, p in zip(test, pred):
        row = {"trace_id": r["id"], "output": p, "raw_output": p}
        if r["id"] in lat: row["latency_ms"] = lat[r["id"]]
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
gold = np.array([r["intent"] for r in test])
summary = {"model": NAME, "machine": platform.platform(), "cpu_count": os.cpu_count(), "threads": torch.get_num_threads(),
           "n_train": len(part["train"]), "n_dev": len(part["validation"]), "n_test": len(test),
           "dev_accuracy_by_C": dev, "chosen_C": best, "embed_train_seconds": round(embed_train_s, 1),
           "batched_requests_per_second": round(len(test) / batch_s, 1), "batch_size": 128,
           "latency_rows": len(lat), "test_accuracy_raw": round(float((pred == gold).mean()), 4)}
json.dump(summary, open(OUT / "e5-small-lr-summary.json", "w"), indent=2); print(summary)
