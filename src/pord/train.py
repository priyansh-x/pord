"""LoRA training entry point. Heavy libraries are optional."""

from __future__ import annotations

from pathlib import Path

from pord.provenance import summarise, training_gate
from pord.store import write_json, write_yaml


def prepare_training(
    traces: list[dict],
    train_ids: list[str],
    validation_ids: list[str],
    heldout_ids: list[str],
    policy: str,
    confirmed: bool,
    output_dir: Path,
) -> dict:
    overlap = set(train_ids) & set(heldout_ids)
    if overlap:
        raise ValueError("Training split overlaps the held-out split")
    if set(validation_ids) & set(heldout_ids):
        raise ValueError("Validation split overlaps the held-out split")
    summary = summarise(traces, train_ids)
    allowed, message = training_gate(summary, policy, confirmed)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(output_dir / "provenance.json", summary)
    record = {"allowed": allowed, "message": message, "policy": policy, "summary": summary}
    write_json(output_dir / "gate.json", record)
    if not allowed:
        raise PermissionError(message)
    return record


def run_lora(base_model: str, train_rows: list[dict], validation_rows: list[dict], output_dir: Path, max_steps: int = 20) -> dict:
    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, get_peft_model
        from transformers import AutoModelForCausalLM, AutoTokenizer, DataCollatorForLanguageModeling, Trainer, TrainingArguments
    except ImportError as exc:
        raise RuntimeError(
            "LoRA training needs the optional packages. Install with `pip install 'pord[train]'` on a machine with enough memory."
        ) from exc

    tokenizer = AutoTokenizer.from_pretrained(base_model)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(base_model)
    model = get_peft_model(
        model,
        LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM"),
    )

    def render(row: dict) -> dict:
        messages = list(row["input_messages"]) + [{"role": "assistant", "content": row["target"]}]
        if getattr(tokenizer, "chat_template", None):
            text = tokenizer.apply_chat_template(messages, tokenize=False)
        else:
            text = "\n".join(str(message.get("content", "")) for message in messages)
        return tokenizer(text, truncation=True, max_length=256)

    train_ds = Dataset.from_list(train_rows).map(render)
    eval_ds = Dataset.from_list(validation_rows).map(render) if validation_rows else None
    eval_every = max(1, min(10, max_steps))
    use_validation = eval_ds is not None
    training_kwargs = {
        "output_dir": str(output_dir / "checkpoints"),
        "per_device_train_batch_size": 1,
        "max_steps": max_steps,
        "learning_rate": 1e-4,
        "logging_steps": 5,
        "eval_strategy": "steps" if use_validation else "no",
        "save_strategy": "steps" if use_validation else "no",
        "report_to": [],
        "fp16": False,
        "bf16": bool(torch.cuda.is_available()),
        "dataloader_pin_memory": False,
    }
    if use_validation:
        training_kwargs.update(
            {
                "eval_steps": eval_every,
                "save_steps": eval_every,
                "save_total_limit": 2,
                "load_best_model_at_end": True,
                "metric_for_best_model": "eval_loss",
                "greater_is_better": False,
            }
        )
    args = TrainingArguments(**training_kwargs)
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        data_collator=DataCollatorForLanguageModeling(tokenizer, mlm=False),
    )
    trainer.train()
    adapter_dir = output_dir / "adapter"
    # load_best_model_at_end leaves the lowest validation-loss adapter on the model.
    trainer.model.save_pretrained(adapter_dir)
    tokenizer.save_pretrained(adapter_dir)
    result = {
        "base_model": base_model,
        "method": "lora",
        "adapter_path": str(adapter_dir),
        "max_steps": max_steps,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "validation_examples": len(validation_rows),
        "heldout_used": False,
        "checkpoint_selection": "best validation loss" if use_validation else "final step, no validation split",
        "best_validation_loss": getattr(trainer.state, "best_metric", None),
        "best_checkpoint": getattr(trainer.state, "best_model_checkpoint", None),
    }
    write_yaml(output_dir / "training.yaml", result)
    return result
