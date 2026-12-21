"""Claude baseline for MASSIVE intent via headless Claude Code (`claude -p`) on the user's Claude plan.

One request per test row. Each call sees only the frozen system prompt and the utterance, never the label.
Records per request: output, latency_ms (duration_api_ms reported by Claude Code), token counts, and
Claude Code's list-price cost (costBasis "list"). Claude Code adds about 1,170 tokens of its own to every
request, so token counts and cost are higher than a direct API call would be.

Usage: python3 claude_baseline.py <pord logs.jsonl> <out-dir> <model> <rows: pilot|all> [workers]
"""
import concurrent.futures as cf, json, os, subprocess, sys, tempfile, time
from pathlib import Path

LOGS, OUT, MODEL, WHICH = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
WORKERS = int(sys.argv[5]) if len(sys.argv) > 5 else 4
rows = [json.loads(l) for l in open(LOGS, encoding="utf-8")]
INTENTS = sorted({r["intent"] for r in rows}); assert len(INTENTS) == 60
SYSTEM = ("Classify the user's request to a voice assistant. Reply with exactly one of these intent labels "
          "and nothing else: " + ", ".join(INTENTS) + ".")
test = [r for r in rows if r["published_split"] == "test"]
def num(r): return int(r["id"].split("-", 2)[2])
if WHICH == "pilot":  # pre-specified: first 100 per language by numeric MASSIVE id
    test = [r for lang in ("en", "hi") for r in sorted([x for x in test if x["language"] == lang], key=num)[:100]]
run_id = f"claude-{MODEL}" + ("-pilot" if WHICH == "pilot" else "")
OUT.mkdir(parents=True, exist_ok=True)
out_path = OUT / f"{run_id}.jsonl"
done = {json.loads(l)["trace_id"] for l in open(out_path)} if out_path.exists() else set()
frozen = OUT / f"{run_id}.frozen.json"
if not frozen.exists():
    json.dump({"id": run_id, "model_alias": MODEL, "via": "claude -p (Claude Code headless, user's Claude plan)",
               "flags": ["--tools ''", "--no-session-persistence", "--output-format json", "--system-prompt"],
               "system_prompt": SYSTEM, "rows": len(test), "selection": WHICH, "workers": WORKERS,
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(frozen, "w"), indent=1)
work = tempfile.mkdtemp()

def call(r):
    for attempt in range(4):
        p = subprocess.run(["claude", "-p", r["text"], "--model", MODEL, "--system-prompt", SYSTEM, "--tools", "",
                            "--no-session-persistence", "--output-format", "json"],
                           capture_output=True, text=True, cwd=work, timeout=180)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            d = {}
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

todo = [r for r in test if r["id"] not in done]
t0 = time.time(); n = 0
with open(out_path, "a", encoding="utf-8") as f, cf.ThreadPoolExecutor(WORKERS) as ex:
    for res in ex.map(call, todo):
        if "error" in res:
            print("ERROR", res); continue
        f.write(json.dumps(res, ensure_ascii=False) + "\n"); f.flush(); n += 1
        if n % 50 == 0: print(n, "done", round(time.time() - t0), "s", flush=True)
print("finished", n, "new rows in", round(time.time() - t0), "s")
