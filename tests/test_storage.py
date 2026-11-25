"""Tests for local JSON storage."""

from __future__ import annotations

import json

from llm_chat_log.models import Chat
from llm_chat_log.storage import ChatStore


def test_save_get_delete_roundtrip(tmp_path):
    store = ChatStore(tmp_path)
    chat = Chat(id="chat-1", title="First chat", model="llama3.2", endpoint="http://localhost:11434/v1")
    chat.add_message("user", "hello")
    chat.add_message("assistant", "hi there")

    store.save(chat)

    loaded = store.get("chat-1")
    assert loaded is not None
    assert loaded.title == "First chat"
    assert len(loaded.messages) == 2
    assert loaded.messages[1].content == "hi there"

    # File exists on disk and is valid JSON.
    files = list(tmp_path.glob("*.json"))
    assert len(files) == 1
    with files[0].open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    assert data["id"] == "chat-1"

    assert store.delete("chat-1") is True
    assert store.get("chat-1") is None
    assert store.delete("chat-1") is False


def test_list_returns_newest_first(tmp_path):
    store = ChatStore(tmp_path)
    first = Chat(id="a", title="A", model="m", endpoint="e")
    first.add_message("user", "one")
    second = Chat(id="b", title="B", model="m", endpoint="e")
    second.add_message("user", "two")
    store.save(first)
    store.save(second)

    chats = store.list()
    assert [chat.id for chat in chats] == ["b", "a"]


def test_list_ignores_broken_files(tmp_path, caplog):
    store = ChatStore(tmp_path)
    good = Chat(id="good", title="Good", model="m", endpoint="e")
    store.save(good)
    (tmp_path / "broken.json").write_text("{ not valid json", encoding="utf-8")

    chats = store.list()
    assert [chat.id for chat in chats] == ["good"]
