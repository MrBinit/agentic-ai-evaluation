from functools import lru_cache
from pathlib import Path
import yaml


def _get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _get_prompt_path() -> Path:
    return _get_project_root() / "config" / "prompt.yaml"


@lru_cache
def get_prompts() -> dict:
    prompt_path = _get_prompt_path()

    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

    if not prompt_path.is_file():
        raise ValueError(f"Prompt path is not a file: {prompt_path}")

    with prompt_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if not isinstance(data, dict):
        raise ValueError("Invalid prompt format: root must be a dictionary")

    return data
