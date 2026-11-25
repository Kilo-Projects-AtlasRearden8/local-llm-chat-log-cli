"""Tests for the OpenAI-compatible chat client."""

from __future__ import annotations

import pytest

from llm_chat_log.client import DEFAULT_ENDPOINT, ChatClient, ChatClientError


def test_default_endpoint_is_ollama():
    assert DEFAULT_ENDPOINT == "http://localhost:11434/v1"


def test_list_models(mock_endpoint):
    client = ChatClient(base_url=mock_endpoint)
    models = client.list_models()
    ids = [model["id"] for model in models]
    assert "llama3.2" in ids
    assert "mistral" in ids


def test_chat_returns_assistant_reply(mock_endpoint):
    client = ChatClient(base_url=mock_endpoint)
    response = client.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": "hello"}],
        temperature=0.7,
    )
    assert response["object"] == "chat.completion"
    assert client.assistant_reply(response) == "mock reply to: hello"


def test_chat_uses_timeout_and_reports_errors():
    client = ChatClient(base_url="http://127.0.0.1:9", timeout=2)
    with pytest.raises(ChatClientError):
        client.chat(model="llama3.2", messages=[{"role": "user", "content": "hi"}])
