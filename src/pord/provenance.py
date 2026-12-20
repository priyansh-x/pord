"""Training-data provenance checks. This is a warning system, not legal advice."""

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
