"""Tests for chat search."""

from __future__ import annotations

from llm_chat_log.models import Chat
from llm_chat_log.search import search


def _chat(chat_id: str, title: str, content: str) -> Chat:
    chat = Chat(id=chat_id, title=title, model="m", endpoint="e")
    chat.add_message("user", content)
    return chat


def test_search_matches_title_and_content():
    chats = [_chat("a", "Ollama tips", "how do I run ollama"), _chat("b", "Other", "unrelated topic")]
    results = search(chats, "ollama")
    assert len(results) == 1
    assert results[0].chat.id == "a"


def test_search_is_case_insensitive():
    chats = [_chat("a", "Title", "Hello World")]
    results = search(chats, "hello world")
    assert len(results) == 1


def test_search_returns_empty_for_no_match():
    chats = [_chat("a", "Title", "content")]
    assert search(chats, "zzz") == []
