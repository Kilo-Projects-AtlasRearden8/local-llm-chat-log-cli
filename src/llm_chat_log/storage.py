"""Local JSON storage for archived chats."""

from __future__ import annotations

import builtins
import json
import os
import tempfile
from pathlib import Path

from .models import Chat


class ChatStore:
    """Persists chats as individual JSON files in a local directory."""

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

    def _path(self, chat_id: str) -> Path:
        return self.directory / f"{chat_id}.json"

    def save(self, chat: Chat) -> None:
        path = self._path(chat.id)
        tmp_fd, tmp_name = tempfile.mkstemp(dir=str(self.directory), prefix=".tmp-", suffix=".json")
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf-8") as handle:
                json.dump(chat.to_dict(), handle, indent=2, ensure_ascii=False)
                handle.write("\n")
            os.replace(tmp_name, path)
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    def get(self, chat_id: str) -> Chat | None:
        path = self._path(chat_id)
        if not path.exists():
            return None
        with path.open("r", encoding="utf-8") as handle:
            return Chat.from_dict(json.load(handle))

    def delete(self, chat_id: str) -> bool:
        path = self._path(chat_id)
        if not path.exists():
            return False
        path.unlink()
        return True

    def list(self) -> builtins.list[Chat]:
        chats: list[Chat] = []
        for path in sorted(self.directory.glob("*.json")):
            try:
                with path.open("r", encoding="utf-8") as handle:
                    chats.append(Chat.from_dict(json.load(handle)))
            except (OSError, json.JSONDecodeError):
                continue
        chats.sort(key=lambda chat: chat.updated_at, reverse=True)
        return chats

    def all_ids(self) -> builtins.list[str]:
        return sorted(path.stem for path in self.directory.glob("*.json"))
