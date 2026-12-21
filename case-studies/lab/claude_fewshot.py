"""Tuned Claude baseline: retrieved few-shot examples, via headless Claude Code (`claude -p`).

For each request, the K most similar training utterances (multilingual-e5-small cosine similarity,
leak-filtered train split only) are added with their gold intents. This mirrors Interlock's
"retrieval of the most similar solved examples from the same training data".
K is chosen on the dev split (first 100 per language by numeric id) before any test call.

Usage:
  python3 claude_fewshot.py <logs.jsonl> <out-dir> <model> dev <K>     # dev check for one K
  python3 claude_fewshot.py <logs.jsonl> <out-dir> <model> test <K>    # frozen test run
"""
import concurrent.futures as cf, json, os, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np

LOGS, OUT, MODEL, SPLIT, K = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
WORKERS = 4
rows = [json.loads(l) for l in open(LOGS, encoding="utf-8")]
INTENTS = sorted({r["intent"] for r in rows}); assert len(INTENTS) == 60
SYSTEM = ("Classify the user's request to a voice assistant. Reply with exactly one of these intent labels "
          "and nothing else: " + ", ".join(INTENTS) + ".")
train = [r for r in rows if r["published_split"] == "train"]
def num(r): return int(r["id"].split("-", 2)[2])
if SPLIT == "dev":
    target = [r for lang in ("en", "hi") for r in sorted([x for x in rows if x["published_split"] == "validation" and x["language"] == lang], key=num)[:100]]
else:
    target = [r for r in rows if r["published_split"] == "test"]

cache = OUT / "e5-train.npy"
from sentence_transformers import SentenceTransformer
enc = SentenceTransformer("intfloat/multilingual-e5-small", device="cpu")
OUT.mkdir(parents=True, exist_ok=True)
if not cache.exists():
    np.save(cache, enc.encode(["query: " + r["text"] for r in train], batch_size=128, normalize_embeddings=True))
E = np.load(cache)
Q = enc.encode(["query: " + r["text"] for r in target], batch_size=128, normalize_embeddings=True)
nbrs = np.argsort(-(Q @ E.T), axis=1)[:, :K] if K else np.zeros((len(target), 0), int)

def user_msg(i, r):
    if not K:
        return r["text"]
    ex = "\n".join(f"{train[j]['text']} => {train[j]['intent']}" for j in nbrs[i])
    return f"Solved examples:\n{ex}\n\nClassify this request:\n{r['text']}"

run_id = f"claude-{MODEL}-fewshot{K}" + ("-dev" if SPLIT == "dev" else "")
out_path = OUT / f"{run_id}.jsonl"
frozen = OUT / f"{run_id}.frozen.json"
if not frozen.exists():
    json.dump({"id": run_id, "model_alias": MODEL, "via": "claude -p (Claude Code headless, user's Claude plan)",
               "k_retrieved_examples": K, "retriever": "intfloat/multilingual-e5-small cosine, leak-filtered train split",
               "system_prompt": SYSTEM, "rows": len(target), "split": SPLIT,
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(frozen, "w"), indent=1)
done = {json.loads(l)["trace_id"] for l in open(out_path)} if out_path.exists() else set()
work = tempfile.mkdtemp()

def call(item):
    i, r = item
    for attempt in range(4):
        p = subprocess.run(["claude", "-p", user_msg(i, r), "--model", MODEL, "--system-prompt", SYSTEM, "--tools", "",
                            "--no-session-persistence", "--output-format", "json"],
                           capture_output=True, text=True, cwd=work, timeout=180)
        try: d = json.loads(p.stdout)
        except json.JSONDecodeError: d = {}
        if d and not d.get("is_error"):
            u = d["usage"]; text = (d.get("result") or "").strip()
            mu = next(iter(d.get("modelUsage", {}).items()), (None, {}))
            return {"trace_id": r["id"], "output": text if text in INTENTS else "", "raw_output": text,
                    "latency_ms": d.get("duration_api_ms"),
                    "input_tokens": u["input_tokens"] + u["cache_creation_input_tokens"] + u["cache_read_input_tokens"],
                    "output_tokens": u["output_tokens"], "cache_read_input_tokens": u["cache_read_input_tokens"],
                    "cost_usd_list": d.get("total_cost_usd"), "served_model": mu[0]}
        time.sleep(10 * (attempt + 1))
    return {"trace_id": r["id"], "error": (p.stdout or p.stderr)[-300:]}

todo = [(i, r) for i, r in enumerate(target) if r["id"] not in done]
n = 0; t0 = time.time()
with open(out_path, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(WORKERS) as ex:
    for res in ex.map(call, todo):
        if "error" in res: print("ERROR", res); continue
        f.write(json.dumps(res, ensure_ascii=False) + "\n"); f.flush(); n += 1
print("finished", n, "rows in", round(time.time() - t0), "s")
if SPLIT == "dev":
    gold = {r["id"]: r for r in target}; R = [json.loads(l) for l in open(out_path)]
    for lang in ("en", "hi"):
        rs = [x for x in R if gold[x["trace_id"]]["language"] == lang]
        print(lang, len(rs), "dev accuracy", round(sum(x["output"] == gold[x["trace_id"]]["intent"] for x in rs) / len(rs), 3))
