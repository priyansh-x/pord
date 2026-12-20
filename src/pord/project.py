"""A pord project is a folder the engineer controls."""

from __future__ import annotations

from pathlib import Path

from pord.store import read_yaml, write_yaml

PROJECT_FILE = "pord.yaml"


class ProjectError(RuntimeError):
    pass


def find_project(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / PROJECT_FILE).exists():
            return candidate
    raise ProjectError("No pord.yaml found. Run `pord init` in the project folder.")


def init_project(path: Path, name: str) -> Path:
    path = path.resolve()
    path.mkdir(parents=True, exist_ok=True)
    config_path = path / PROJECT_FILE
    if config_path.exists():
        raise ProjectError(f"{config_path} already exists")
    write_yaml(
        config_path,
        {
            "name": name,
            "offline": False,
            "training_policy": "warn",
            "price_table": "prices.yaml",
            "usd_inr": None,
            "intended_use": "commercial",
        },
    )
    for folder in ("traces", "tasks", "reports", "bundles"):
        (path / folder).mkdir(exist_ok=True)
    here = Path(__file__).resolve()
    prices_src = next(
        (candidate for candidate in (here.parents[2] / "prices" / "default.yaml", here.parents[3] / "prices" / "default.yaml") if candidate.exists()),
        here.parents[2] / "prices" / "default.yaml",
    )
    target = path / "prices.yaml"
    if prices_src.exists() and not target.exists():
        target.write_text(prices_src.read_text(encoding="utf-8"), encoding="utf-8")
    return path


def load_config(project: Path) -> dict:
    return read_yaml(project / PROJECT_FILE)


def task_dir(project: Path, task_id: str) -> Path:
    path = project / "tasks" / task_id
    path.mkdir(parents=True, exist_ok=True)
    return path
