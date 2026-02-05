import os
from functools import lru_cache
from pathlib import Path
from typing import Dict, Any
import yaml


def _get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _get_default_config_path() -> Path:
    return _get_project_root() / "config" / "test.yaml"


def _get_config_path() -> Path:
    env_path = os.getenv("APP_CONFIG_PATH")
    return Path(env_path).expanduser().resolve() if env_path else _get_default_config_path()


@lru_cache
def get_test_config() -> Dict[str, Any]:
    config_path = _get_config_path()

    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")

    if not config_path.is_file():
        raise ValueError(f"Config path is not a file: {config_path}")

    with config_path.open("r", encoding="utf-8") as f:
        config_data = yaml.safe_load(f) or {}

    if not isinstance(config_data, dict):
        raise ValueError("Invalid config format: root of YAML must be a dictionary")

    return config_data
