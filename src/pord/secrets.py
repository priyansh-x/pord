"""Load local secrets into the environment. Existing environment values win."""

from __future__ import annotations

import os
from pathlib import Path


def load_secrets(project: Path) -> list[str]:
    loaded = []
    for name in (".pord-secrets", ".env"):
        path = project / name
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            text = line.strip()
            if not text or text.startswith("#") or "=" not in text:
                continue
            key, value = text.split("=", 1)
            key = key.strip()
            if key and key not in os.environ:
                os.environ[key] = value.strip().strip('"').strip("'")
                loaded.append(key)
    return loaded
