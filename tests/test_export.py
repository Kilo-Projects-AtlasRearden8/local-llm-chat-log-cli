"""Tests for JSON/Markdown export."""

from __future__ import annotations

import json

from llm_chat_log.export import export, to_json, to_markdown
from llm_chat_log.models import Chat


def _chat() -> Chat:
    chat = Chat(id="chat-1", title="My chat", model="llama3.2", endpoint="http://localhost:11434/v1")
    chat.add_message("user", "hello")
    chat.add_message("assistant", "hi there")
    return chat


def test_to_json_roundtrip():
    chat = _chat()
    from llm_chat_log.models import Chat as C
    assert C.from_dict(json.loads(to_json(chat))).id == "chat-1"


def test_to_markdown_contains_sections(tmp_path):
    chat = _chat()
    md = to_markdown(chat)
    assert "# My chat" in md
    assert "llama3.2" in md
    assert "## You" in md
    assert "## Assistant" in md
    assert "hello" in md
    assert "hi there" in md


def test_export_writes_json_and_markdown(tmp_path):
    chat = _chat()
    json_path = tmp_path / "out.json"
    md_path = tmp_path / "out.md"
    export(chat, json_path, format="json")
    export(chat, md_path, format="md")
    assert json_path.exists()
    assert md_path.exists()
    assert json.loads(json_path.read_text(encoding="utf-8"))["id"] == "chat-1"
    assert "# My chat" in md_path.read_text(encoding="utf-8")


def test_export_rejects_bad_format(tmp_path):
    chat = _chat()
    try:
        export(chat, tmp_path / "out.txt", format="txt")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for unsupported format")
