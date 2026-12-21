"""CPU floor for MASSIVE intent classification (E1).

Character n-gram TF-IDF plus logistic regression, one model per locale.
C is chosen on the dev split; the test split is scored once.
Usage: python3 massive_floor.py <massive-1.1-data-dir> <out-dir> <dropped.json>
Train and dev rows listed in dropped.json (near-duplicates of a later split) are excluded.
Data: MASSIVE 1.1, CC BY 4.0, Amazon. Not stored in git.
"""
import json, platform, sys, time
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
DROP = {d["id"] for d in json.load(open(sys.argv[3]))}
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(7)
Cs = [1, 3, 10, 30]
summary = {"task": "MASSIVE 1.1 intent, 60 intents", "system": "char 1-5gram tfidf + logistic regression",
           "machine": platform.platform(), "cpu_count": __import__("os").cpu_count(), "locales": {}}

def boot(correct, n=2000):
    idx = rng.integers(0, len(correct), (n, len(correct)))
    m = correct[idx].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))

for loc in ["en-US", "hi-IN"]:
    rows = [json.loads(x) for x in open(DATA / f"{loc}.jsonl", encoding="utf-8")]
    rows = [r for r in rows if f"{loc}-{r['id']}" not in DROP]
    part = {p: [r for r in rows if r["partition"] == p] for p in ("train", "dev", "test")}
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 5), sublinear_tf=True, min_df=2)
    Xtr = vec.fit_transform([r["utt"] for r in part["train"]]); ytr = [r["intent"] for r in part["train"]]
    Xdv = vec.transform([r["utt"] for r in part["dev"]]); ydv = [r["intent"] for r in part["dev"]]
    dev = {}
    for C in Cs:
        m = LogisticRegression(C=C, max_iter=3000).fit(Xtr, ytr)
        dev[C] = float((m.predict(Xdv) == np.array(ydv)).mean())
    best = max(dev, key=dev.get)
    t0 = time.perf_counter()
    model = LogisticRegression(C=best, max_iter=3000).fit(Xtr, ytr)
    train_s = time.perf_counter() - t0
    test = part["test"]; texts = [r["utt"] for r in test]
    lat = []
    for t in texts[:500]:
        s = time.perf_counter(); model.predict(vec.transform([t])); lat.append((time.perf_counter() - s) * 1000)
    s = time.perf_counter(); pred = model.predict(vec.transform(texts)); batch_s = time.perf_counter() - s
    gold = np.array([r["intent"] for r in test]); correct = (pred == gold).astype(float)
    lo, hi = boot(correct)
    with open(OUT / f"floor-{loc}.jsonl", "w", encoding="utf-8") as f:
        for r, p in zip(test, pred):
            f.write(json.dumps({"trace_id": f"{loc}-{r['id']}", "id": r["id"], "gold": r["intent"], "output": p}, ensure_ascii=False) + "\n")
    summary["locales"][loc] = {"n_test": len(test), "accuracy": round(float(correct.mean()), 4),
        "ci95": [round(lo, 4), round(hi, 4)], "dev_accuracy_by_C": dev, "chosen_C": best,
        "train_seconds": round(train_s, 2), "latency_ms_p50_single": round(float(np.percentile(lat, 50)), 3),
        "latency_ms_p95_single": round(float(np.percentile(lat, 95)), 3),
        "batch_requests_per_second": round(len(test) / batch_s, 1), "n_train": len(part["train"])}
    print(loc, summary["locales"][loc])
# paired en vs hi on the same parallel ids
en = {json.loads(l)["id"]: json.loads(l) for l in open(OUT / "floor-en-US.jsonl")}
hi = {json.loads(l)["id"]: json.loads(l) for l in open(OUT / "floor-hi-IN.jsonl")}
ids = sorted(set(en) & set(hi))
d = np.array([(hi[i]["output"] == hi[i]["gold"]) - (en[i]["output"] == en[i]["gold"]) for i in ids], float)
summary["paired_hi_minus_en"] = {"n": len(ids), "diff": round(float(d.mean()), 4), "ci95": [round(x, 4) for x in boot(d)]}
json.dump(summary, open(OUT / "floor-summary.json", "w"), indent=2)
print(summary["paired_hi_minus_en"])
