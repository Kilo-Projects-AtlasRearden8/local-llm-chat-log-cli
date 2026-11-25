"""Tests for the CLI end-to-end against the mock endpoint."""

from __future__ import annotations

import io
from contextlib import redirect_stdout

from llm_chat_log.cli import main


def _run(argv, tmp_path):
    buf = io.StringIO()
    full = ["--data-dir", str(tmp_path)] + argv
    with redirect_stdout(buf):
        code = main(full)
    return code, buf.getvalue()


def test_send_archives_and_replies(mock_endpoint, tmp_path):
    code, output = _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "hello world"],
        tmp_path,
    )
    assert code == 0
    assert "Saved chat" in output
    assert "mock reply to: hello world" in output


def test_send_appends_to_existing_chat(mock_endpoint, tmp_path):
    code, _ = _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "first", "--chat-id", "keep"],
        tmp_path,
    )
    assert code == 0
    code, output = _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "second", "--chat-id", "keep"],
        tmp_path,
    )
    assert code == 0
    code, output = _run(["show", "keep"], tmp_path)
    assert code == 0
    assert "first" in output
    assert "second" in output


def test_list_shows_chats(mock_endpoint, tmp_path):
    _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "list me"],
        tmp_path,
    )
    code, output = _run(["list"], tmp_path)
    assert code == 0
    assert "Archived chats" in output


def test_search_finds_archived_chat(mock_endpoint, tmp_path):
    _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "unique needle here"],
        tmp_path,
    )
    code, output = _run(["search", "needle"], tmp_path)
    assert code == 0
    assert "needle" in output or "Unique" in output


def test_export_writes_file(mock_endpoint, tmp_path):
    _run(
        ["send", "--endpoint", mock_endpoint, "--model", "llama3.2", "--message", "export me"],
        tmp_path,
    )
    # find the chat id from list output
    code, output = _run(["list"], tmp_path)
    chat_id = None
    for line in output.splitlines():
        token = line.strip().split()[0] if line.strip() else ""
        if token and not token.startswith(("Archived", "No", "-")):
            chat_id = token
            break
    assert chat_id is not None
    out = tmp_path / "exported.md"
    code, output = _run(["export", chat_id, "--format", "md", "--output", str(out)], tmp_path)
    assert code == 0
    assert out.exists()
    assert "# " in out.read_text(encoding="utf-8")


def test_missing_model_errors(tmp_path):
    code, output = _run(["send", "--endpoint", "http://localhost:11434/v1", "--message", "x"], tmp_path)
    assert code == 2
    assert "no model specified" in output


def test_show_unknown_chat_errors(tmp_path):
    code, output = _run(["show", "nope"], tmp_path)
    assert code == 1
    assert "not found" in output


def test_config_shows_defaults(tmp_path):
    code, output = _run(["config"], tmp_path)
    assert code == 0
    assert "endpoint:" in output
    assert "http://localhost:11434/v1" in output
