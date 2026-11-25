"""Search over archived chats."""

from __future__ import annotations

from dataclasses import dataclass

from .models import Chat


@dataclass
class SearchResult:
    chat: Chat
    matches: list[str]


def search(chats: list[Chat], query: str) -> list[SearchResult]:
    """Return chats whose title or messages contain the query (case-insensitive)."""
    term = query.lower()
    results: list[SearchResult] = []
    for chat in chats:
        matches: list[str] = []
        if term in chat.title.lower():
            matches.append(f"title: {chat.title}")
        for message in chat.messages:
            if term in message.content.lower():
                matches.append(message.content.strip().splitlines()[0][:100])
                break
        if matches:
            results.append(SearchResult(chat=chat, matches=matches))
    results.sort(key=lambda item: item.chat.updated_at, reverse=True)
    return results
