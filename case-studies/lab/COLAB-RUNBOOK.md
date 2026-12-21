# Colab runbook: MASSIVE Hindi (experiment E1)

Hand this file to whoever runs the notebook. Follow it exactly. Do not improvise the protocol: a run that breaks a rule below cannot be used in a case study.

Goal: score open models on MASSIVE 1.1 intent classification (60 intents) in English and Hindi, on a Google Colab GPU, and save outputs Pord can import with `pord import-run`.

## 0. Rules (do not break)

1. **The test split is touched once per run.** All prompt choices and settings are picked on the dev split. Never look at test accuracy and then change anything. If you must change something after seeing test results, write it in `CHANGES.md` with the time and reason, and rerun everything.
2. **Freeze before testing.** Before each test run, save that run's config file (section 5). Its contents must match what actually ran.
3. **Never estimate a number.** If something was not measured, leave the field out. Do not fill in latency, tokens or cost by guessing.
4. **Record where it ran:** GPU name from `nvidia-smi`, Colab runtime type, library versions.
5. **No paid APIs.** Open models only, run on the Colab GPU.
6. **Do not train on dev or test rows.** Training uses the `train` partition only.

A ready-to-run notebook implementing this runbook is `case-studies/lab/massive_gpu.ipynb`. Use it rather than assembling the code below by hand.

## 1. Setup

Transformers is pinned below version 5: version 5 rejects `warmup_ratio`, which the frozen training schedule uses. Do not remove the pin.

Runtime: GPU, Tesla T4 (free tier is fine). Record what you actually got.

```python
!nvidia-smi
!pip install -q "transformers>=4.51,<5" accelerate bitsandbytes peft datasets
import torch, transformers, peft, platform, json, time, hashlib, os
print(torch.__version__, transformers.__version__, peft.__version__, platform.platform())
```

Download MASSIVE 1.1 (CC BY 4.0, Amazon). Check the MD5.

```python
!wget -q https://amazon-massive-nlu-dataset.s3.amazonaws.com/amazon-massive-dataset-1.1.tar.gz
!md5sum amazon-massive-dataset-1.1.tar.gz   # expected: 1d84200c8322aa30a2c5d2125869085d
!tar xzf amazon-massive-dataset-1.1.tar.gz
```

Expected counts per locale: train 11,514, dev 2,033, test 2,974. Stop if they differ.

## 2. Data

Use only `1.1/data/en-US.jsonl` and `1.1/data/hi-IN.jsonl`. Fields: `id`, `partition`, `intent`, `utt`.

**Trace id rule (Pord depends on this):** `trace_id = f"{locale}-{id}"`, for example `hi-IN-0`, `en-US-0`.

```python
def load(loc):
    rows = [json.loads(l) for l in open(f"1.1/data/{loc}.jsonl", encoding="utf-8")]
    for r in rows: r["trace_id"] = f"{loc}-{r['id']}"
    return rows
rows = load("en-US") + load("hi-IN")
split = {p: [r for r in rows if r["partition"] == p] for p in ("train", "dev", "test")}
INTENTS = sorted({r["intent"] for r in rows})
assert len(INTENTS) == 60

# Leak filter (required). Download the list of 525 train/dev rows that near-duplicate a later split:
# https://raw.githubusercontent.com/priyansh-x/pord/claude/practical-dirac-6bo2q7/case-studies/massive-hindi/dropped.json
# (or copy case-studies/massive-hindi/dropped.json from the repo into Colab).
DROP = {d["id"] for d in json.load(open("dropped.json"))}
assert len(DROP) == 525
split["train"] = [r for r in split["train"] if r["trace_id"] not in DROP]
split["dev"] = [r for r in split["dev"] if r["trace_id"] not in DROP]
assert len(split["train"]) == 22557 and len(split["dev"]) == 4012 and len(split["test"]) == 5948
```

The test split is never filtered. Train and dev lose the rows that would leak test or dev text into training.

## 3. Prompt (fixed for every run)

```python
SYSTEM = ("Classify the user's request to a voice assistant. Reply with exactly one of these intent labels "
          "and nothing else: " + ", ".join(INTENTS) + ".")
def messages(utt): return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": utt}]
```

For Qwen3, pass `enable_thinking=False` to `apply_chat_template`. Greedy decoding (`do_sample=False`), `max_new_tokens=16`. Strip whitespace from the reply. Save the reply exactly as `raw_output`. Set `output` to the reply if it is one of the 60 labels, else the empty string.

## 4. The runs

Run in this order. Each run produces the files in section 5.

| Run id | Model | Loading | Decoding | Training |
| --- | --- | --- | --- | --- |
| `qwen3-4b` | Qwen/Qwen3-4B | fp16 | free | none |
| `qwen3-4b-constrained` | Qwen/Qwen3-4B | fp16 | constrained to the 60 labels | none |
| `qwen3-8b-4bit` | Qwen/Qwen3-8B | 4-bit nf4 | free | none |
| `qwen3-8b-4bit-constrained` | Qwen/Qwen3-8B | 4-bit nf4 | constrained | none |
| `qwen3-4b-lora` | Qwen/Qwen3-4B | fp16 base | free | LoRA, section 4.3 |
| `qwen3-4b-lora-constrained` | same adapter | fp16 base | constrained | same adapter |
| `qwen3-8b-qlora` | Qwen/Qwen3-8B | 4-bit nf4 | free | QLoRA, section 4.3 |
| `qwen3-8b-qlora-constrained` | same adapter | 4-bit | constrained | same adapter |

If Colab time runs out, finish the runs in order and report which ones were not done. A partial run (fewer than all 5,948 test rows) is reported as partial and cannot be used for a decision.

### 4.1 Free decoding

```python
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
def load_model(name, four_bit):
    tok = AutoTokenizer.from_pretrained(name); tok.padding_side = "left"
    q = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16) if four_bit else None
    m = AutoModelForCausalLM.from_pretrained(name, torch_dtype=torch.float16, quantization_config=q, device_map="cuda")
    return tok, m.eval()

def prompts(tok, batch):
    return [tok.apply_chat_template(messages(r["utt"]), tokenize=False, add_generation_prompt=True, enable_thinking=False) for r in batch]

@torch.no_grad()
def generate(tok, model, batch, constrained=None):
    enc = tok(prompts(tok, batch), return_tensors="pt", padding=True).to("cuda")
    out = model.generate(**enc, max_new_tokens=16, do_sample=False, prefix_allowed_tokens_fn=constrained,
                         pad_token_id=tok.pad_token_id or tok.eos_token_id)
    res = []
    for i, r in enumerate(batch):
        gen = out[i, enc["input_ids"].shape[1]:]
        text = tok.decode(gen, skip_special_tokens=True).strip()
        res.append({"trace_id": r["trace_id"], "raw_output": text, "output": text if text in INTENTS else "",
                    "input_tokens": int(enc["attention_mask"][i].sum()), "output_tokens": int((gen != tok.pad_token_id).sum())})
    return res
```

### 4.2 Constrained decoding

Allow only token sequences that spell one of the 60 labels, then end.

```python
def make_constraint(tok, prompt_len):
    seqs = [tok(l, add_special_tokens=False)["input_ids"] + [tok.eos_token_id] for l in INTENTS]
    def fn(batch_id, ids):
        gen = ids[prompt_len:].tolist()
        allowed = {s[len(gen)] for s in seqs if len(s) > len(gen) and s[:len(gen)] == gen}
        return list(allowed) or [tok.eos_token_id]
    return fn
```

With left padding, every row in a batch shares `prompt_len = enc["input_ids"].shape[1]`, so build the function after tokenising the batch and pass it to `generate`. In the constrained runs, `output` must always be a valid label.

### 4.3 Training (LoRA and QLoRA)

- Data: `split["train"]` after the leak filter, both locales (22,557 rows). The target is the gold intent label as the assistant reply, using the same prompt as section 3. Loss on the reply tokens only.
- LoRA: r=16, alpha=32, dropout 0.05, target modules `q_proj,k_proj,v_proj,o_proj`. 1 epoch, learning rate 2e-4, cosine schedule, warm-up 3%, effective batch 32, max length 512 (prompts are 276 to 439 tokens with the Qwen3 tokenizer; 256 would cut off every gold label), fp16, seed 7.
- QLoRA for 8B: same settings, base loaded in 4-bit nf4, gradient checkpointing on.
- Check the adapter on 500 dev rows per locale before the test run. Record that dev accuracy.
- **If one epoch will take more than 3 hours on the T4**, train on a fixed random sample of 6,000 rows per locale (seed 7) instead, and write that in the config. Do not change any other setting.
- Record wall-clock training time, steps, final training loss, and peak GPU memory (`torch.cuda.max_memory_allocated()`).
- Save the adapter (`adapter_model.safetensors`, `adapter_config.json`).

### 4.4 Dev check (before each test run)

Score 500 dev rows per locale: the first 500 remaining after the leak filter, sorted by `int(id)` (numeric, not text order). Record dev accuracy per locale in the config. Do not change the prompt based on it. The dev check exists to catch broken runs, not to tune.

### 4.5 Test run

1. **Batched pass for outputs:** all 5,948 test rows, batch size 32. Record total wall-clock seconds and rows per second as `batched_requests_per_second`, with the batch size.
2. **Latency pass:** the first 300 test rows for each locale, sorted by `int(id)` (numeric, not text order), batch size 1, one request at a time. Time each `generate` call with `torch.cuda.synchronize()` before and after. Write `latency_ms` on those 600 rows only. Other rows get no `latency_ms` field.

## 5. Output files per run

Put everything in a folder `massive-gpu/`.

**`<run-id>.jsonl`**, one line per test row (5,948 lines):

```json
{"trace_id": "hi-IN-0", "output": "alarm_set", "raw_output": "alarm_set", "input_tokens": 512, "output_tokens": 3, "latency_ms": 141.2}
```

`latency_ms` only on the 600 latency-pass rows.

**`<run-id>.yaml`**, the frozen config, written before the test run:

```yaml
id: qwen3-4b-lora
type: trained            # existing_model for untrained runs
provider: imported
model: Qwen/Qwen3-4B
hosting: self_hosted
serving_hardware: Tesla T4
utilisation: 0.5
cost_basis: table
licence: Apache-2.0 base model, LoRA adapter trained on MASSIVE 1.1 train split (CC BY 4.0)
loaded_in_4bit: false
decoding: free            # or constrained
adapter: LoRA r=16 alpha=32 dropout=0.05 q,k,v,o
training: {rows: 22557, epochs: 1, lr: 2e-4, effective_batch: 32, max_len: 512, seed: 7, wall_clock_s: null, steps: null, final_loss: null}
dev_accuracy: {en-US: null, hi-IN: null}
batched_requests_per_second: null
batch_size: 32
frozen_at: "2026-12-22T10:00:00Z"
system_prompt: "<the exact SYSTEM string>"
```

Fill in every `null` with the measured value after the run, except `frozen_at`, which is set before. Leave a field out if it was not measured.

**`manifest.json`**, once for the folder: GPU name, Colab runtime type, torch, transformers, peft and bitsandbytes versions, the dataset MD5, and for each run: row count, MD5 of the jsonl, whether it is complete, peak GPU memory, and any problem seen.

**`CHANGES.md`**: every deviation from this runbook, with the time and reason. Empty if none.

**Adapters:** `adapters/<run-id>/` with the two adapter files.

## 6. Self-checks before handing back

```python
for f in sorted(os.listdir("massive-gpu")):
    if f.endswith(".jsonl"):
        rs = [json.loads(l) for l in open(f"massive-gpu/{f}")]
        ids = {r["trace_id"] for r in rs}
        test_ids = {r["trace_id"] for r in split["test"]}
        print(f, len(rs), ids == test_ids, len(ids) == len(rs),
              sum(r["output"] == "" for r in rs), sum("latency_ms" in r for r in rs))
```

Each line must show `5948 True True`, a count of empty outputs (0 for constrained runs), and 600 latency rows.

Do **not** compute or report accuracy as the result. Pord scores the outputs on import so every run is scored the same way.

## 7. Hand back

Zip `massive-gpu/` and commit it to `case-studies/massive-hindi/results/gpu/` on branch `claude/practical-dirac-6bo2q7`, or upload the zip and share it. Then Pord imports each run, adds the CPU floor and the baselines, and writes the case study.

## What is not in this runbook

- **Frontier baselines.** They need a provider API, not Colab, and a decision on paid access.
- **Slot extraction (E2).** It gets its own runbook once E1 is back.
- **Serving cost.** A T4 in Colab is not a production server. The cost line still needs a measured throughput on the hardware a startup would rent, or a serving quote.
