from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class ConfigSource:
    path: Path
    exists: bool


def _candidate_global_paths() -> list[Path]:
    candidates: list[Path] = []
    home = Path.home()
    xdg_home = os.environ.get("XDG_CONFIG_HOME")
    if xdg_home:
        candidates.append(Path(xdg_home) / "ddev" / "global_config.yaml")
    candidates.append(home / ".config" / "ddev" / "global_config.yaml")
    candidates.append(home / ".ddev" / "global_config.yaml")
    return candidates


def find_global_config(explicit_path: str | None = None) -> ConfigSource | None:
    if explicit_path:
        path = Path(explicit_path).expanduser()
        return ConfigSource(path=path, exists=path.is_file())

    for path in _candidate_global_paths():
        if path.is_file():
            return ConfigSource(path=path, exists=True)
    return None


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    if not isinstance(data, dict):
        return {}
    return data


def get_config_value(config: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        if key in config:
            return config[key]
    return None
