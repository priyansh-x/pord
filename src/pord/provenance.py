"""Provenance checks for training data and for the task labels. This is not legal advice."""

from __future__ import annotations

from collections import Counter


def summarise(traces: list[dict], train_ids: list[str]) -> dict:
    wanted = set(train_ids)
    counts = Counter()
    providers = Counter()
    for trace in traces:
        if trace["id"] not in wanted:
            continue
        source = str(trace.get("output_source") or "unknown")
        counts[source] += 1
        if source == "frontier_output":
            providers[str(trace.get("provider") or "unknown")] += 1
    frontier = counts.get("frontier_output", 0)
    return {
        "train_examples": sum(counts.values()),
        "by_source": dict(counts),
        "frontier_providers": dict(providers),
        "includes_frontier_outputs": frontier > 0,
        "frontier_examples": frontier,
    }


def training_gate(summary: dict, policy: str, confirmed: bool) -> tuple[bool, str]:
    if not summary["includes_frontier_outputs"]:
        return True, "No frontier-model outputs in the training split."
    providers = ", ".join(sorted(summary["frontier_providers"])) or "unknown provider"
    message = (
        f"{summary['frontier_examples']} training examples are frontier-model outputs "
        f"from {providers}. Provider terms may restrict using those outputs to train another model. "
        "Pord does not decide whether that training is allowed."
    )
    if policy == "block":
        return False, message + " Policy is block."
    if not confirmed:
        return False, message + " Re-run with --confirm-frontier-training to proceed under the warn policy."
    return True, message + " Confirmed by the operator."


def label_gate(provenance: dict | None, min_sample: int = 20, min_agreement: float = 0.9) -> dict:
    """A switch waits when labels came from a model and no human sample agrees."""
    if not provenance:
        return {
            "recorded": False,
            "switch_allowed": True,
            "warnings": ["Task provenance was not recorded. Record whether the rows and labels are real, synthetic, or model-written."],
        }
    warnings = []
    rows = str(provenance.get("rows") or "unknown")
    labels = str(provenance.get("labels") or "unknown")
    if rows in {"synthetic", "unknown", "mixed"}:
        warnings.append(f"Rows are recorded as {rows}. This comparison is not a startup export.")
    if not provenance.get("licence"):
        warnings.append("Dataset licence was not recorded.")
    switch_allowed = True
    reason = "Labels are recorded as human labels."
    if labels in {"model", "unknown", "mixed"}:
        checked = int(provenance.get("human_checked") or 0)
        agreed = int(provenance.get("human_agreed") or 0)
        agreement = (agreed / checked) if checked else 0.0
        if checked < min_sample or agreement + 1e-9 < min_agreement:
            switch_allowed = False
            reason = (
                f"Labels are recorded as {labels}. A switch waits until a human sample of at least "
                f"{min_sample} labels agrees at least {min_agreement:.0%}."
            )
        else:
            reason = f"Model labels were checked on {checked} examples, agreement {agreement:.3f}."
        warnings.append(reason)
    return {
        "recorded": True,
        "rows": rows,
        "labels": labels,
        "licence": provenance.get("licence"),
        "source": provenance.get("source"),
        "switch_allowed": switch_allowed,
        "reason": reason,
        "warnings": warnings,
    }
