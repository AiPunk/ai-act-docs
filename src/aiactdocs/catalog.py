from __future__ import annotations

from functools import lru_cache
from importlib.resources import files

import yaml


@lru_cache(maxsize=1)
def load() -> dict:
    return yaml.safe_load(files("aiactdocs").joinpath("catalog.yaml").read_text(encoding="utf-8"))
