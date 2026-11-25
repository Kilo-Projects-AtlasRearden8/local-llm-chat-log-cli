"""HTTP client for OpenAI-compatible chat endpoints (default Ollama)."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

DEFAULT_ENDPOINT = "http://localhost:11434/v1"


class ChatClientError(Exception):
    """Raised when the chat endpoint cannot be reached or returns an error."""


class ChatClient:
    """Small stdlib client for OpenAI-compatible /chat/completions endpoints."""

    def __init__(self, base_url: str = DEFAULT_ENDPOINT, timeout: float = 30.0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, body: Any = None) -> Any:
        url = self.base_url + path
        data = json.dumps(body).encode("utf-8") if body is not None else None
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(
            url, data=data, method=method, headers=headers
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise ChatClientError(f"HTTP {exc.code} from {url}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise ChatClientError(f"cannot reach {url}: {exc}") from exc
        if not raw:
            return None
        return json.loads(raw.decode("utf-8"))

    def list_models(self) -> list[dict[str, Any]]:
        data = self._request("GET", "/models")
        if isinstance(data, dict):
            return data.get("data", [])
        return data if isinstance(data, list) else []

    def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float | None = None,
        max_tokens: int | None = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {"model": model, "messages": messages, "stream": stream}
        if temperature is not None:
            body["temperature"] = temperature
        if max_tokens is not None:
            body["max_tokens"] = max_tokens
        return self._request("POST", "/chat/completions", body)

    def assistant_reply(self, response: dict[str, Any]) -> str:
        choices = response.get("choices") or []
        if not choices:
            return ""
        message = choices[0].get("message") or {}
        return message.get("content", "") or ""
