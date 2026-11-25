"""Pytest fixtures: a mock OpenAI-compatible endpoint (stdlib HTTP server)."""

from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import pytest

# Make the src layout importable when running plain `pytest` from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))


class _MockHandler(BaseHTTPRequestHandler):
    """Handles GET /models and POST /chat/completions like Ollama/OpenAI."""

    def log_message(self, format: str, *args: Any) -> None:
        # Silence the default stderr logging during tests.
        return

    def _send_json(self, obj: Any, status: int = 200) -> None:
        body = json.dumps(obj).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = self.path.removeprefix("/v1")
        if path == "/models":
            self._send_json({"data": [{"id": "llama3.2"}, {"id": "mistral"}]})
        else:
            self._send_json({"error": "not found"}, status=404)

    def do_POST(self) -> None:
        path = self.path.removeprefix("/v1")
        if path != "/chat/completions":
            self._send_json({"error": "not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        data = json.loads(raw) if raw else {}
        messages = data.get("messages", [])
        last_user = ""
        for message in reversed(messages):
            if message.get("role") == "user":
                last_user = message.get("content", "")
                break
        reply = f"mock reply to: {last_user}"
        self._send_json(
            {
                "id": "chatcmpl-mock",
                "object": "chat.completion",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": reply},
                        "finish_reason": "stop",
                    }
                ],
            }
        )


@pytest.fixture
def mock_endpoint():
    """Yield a base URL for a throwaway mock OpenAI-compatible server."""
    server = HTTPServer(("127.0.0.1", 0), _MockHandler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/v1"
    finally:
        server.shutdown()
        server.server_close()
