from pathlib import Path

from pord.providers import extract_allowed_label
from pord.split import assert_no_leakage, split_from_tag


def test_extract_allowed_label_reads_a_wrapped_reply():
    allowed = ["payment_failed", "refund_status"]
    assert extract_allowed_label("payment_failed", allowed) == "payment_failed"
    assert extract_allowed_label("Label: refund_status.", allowed) == "refund_status"
    assert extract_allowed_label("not sure", allowed) == "not sure"


def test_published_split_keeps_scenario_groups_together():
    traces = []
    for index, split in enumerate(["train", "train", "validation", "test"]):
        traces.append(
            {
                "id": f"r{index}",
                "conversation_id": f"scn-{split}",
                "language": "hinglish",
                "tags": {"split": split},
            }
        )
    result = split_from_tag(traces, "split")
    assert result["splits"]["heldout"] == ["r3"]
    assert result["splits"]["validation"] == ["r2"]
    assert_no_leakage(traces, result)


def test_fetch_script_is_present():
    assert Path("examples/hinglish-support/fetch.py").exists()
