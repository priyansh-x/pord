from pathlib import Path

from pord.licence import check_licence
from pord.store import read_yaml


EXAMPLE = Path("examples/open-model-candidates")


def test_open_model_example_records_licence_and_where_each_candidate_runs():
    config = read_yaml(EXAMPLE / "candidates.yaml")
    candidates = {item["id"]: item for item in config["candidates"]}
    local = candidates["smollm-local"]
    endpoint = candidates["qwen-endpoint"]
    assert local["provider"] == "local_hf"
    assert local["model"] == "HuggingFaceTB/SmolLM2-135M-Instruct"
    assert local["licence"] == "Apache-2.0"
    assert endpoint["provider"] == "openai_compatible"
    assert endpoint["base_url"].startswith("http://127.0.0.1:")
    assert endpoint["model"] == "Qwen/Qwen3-4B"
    assert endpoint["licence"] == "Apache-2.0"
    assert check_licence(local, "commercial")["eligible"] is True
    assert check_licence(endpoint, "commercial")["eligible"] is True
    readme = (EXAMPLE / "README.md").read_text(encoding="utf-8")
    assert "Apache-2.0" in readme
    assert "local_hf" in readme
    assert "openai_compatible" in readme
    assert "does not download" in readme
    assert "\u2014" not in readme
    pilot = Path("docs/pilot.md").read_text(encoding="utf-8")
    assert "examples/open-model-candidates/candidates.yaml" in pilot
    assert "\u2014" not in pilot
