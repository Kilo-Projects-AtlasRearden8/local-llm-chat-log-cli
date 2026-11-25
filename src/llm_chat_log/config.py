"""Configuration handling for llm-chat-log."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

DEFAULT_ENDPOINT = "http://localhost:11434/v1"
DEFAULT_MODEL = ""


def config_dir() -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg) / "llm-chat-log"
    return Path.home() / ".config" / "llm-chat-log"


def config_path() -> Path:
    return config_dir() / "config.json"


def load_config() -> dict[str, Any]:
    path = config_path()
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def save_config(data: dict[str, Any]) -> None:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)
    tmp.replace(path)


def resolve_endpoint(cli_endpoint: str | None) -> str:
    if cli_endpoint:
        return cli_endpoint
    env = os.environ.get("LLM_CHAT_LOG_ENDPOINT")
    if env:
        return env
    return load_config().get("endpoint", DEFAULT_ENDPOINT)


def resolve_model(cli_model: str | None) -> str:
    if cli_model:
        return cli_model
    env = os.environ.get("LLM_CHAT_LOG_MODEL")
    if env:
        return env
    return load_config().get("model", DEFAULT_MODEL)
