"""Export chats to JSON or Markdown."""

from __future__ import annotations

import json
from pathlib import Path

from .models import Chat


def _role_label(role: str) -> str:
    labels = {"user": "You", "assistant": "Assistant", "system": "System"}
    return labels.get(role, role.capitalize())


def to_json(chat: Chat, pretty: bool = True) -> str:
    if pretty:
        return json.dumps(chat.to_dict(), indent=2, ensure_ascii=False)
    return json.dumps(chat.to_dict(), ensure_ascii=False)


def to_markdown(chat: Chat) -> str:
    lines: list[str] = []
    lines.append(f"# {chat.title or 'Untitled chat'}")
    lines.append("")
    lines.append(f"- **ID:** {chat.id}")
    lines.append(f"- **Model:** {chat.model}")
    lines.append(f"- **Endpoint:** {chat.endpoint}")
    lines.append(f"- **Created:** {chat.created_at}")
    lines.append(f"- **Updated:** {chat.updated_at}")
    lines.append("")
    lines.append("## Messages")
    lines.append("")
    if not chat.messages:
        lines.append("_No messages._")
        lines.append("")
    for message in chat.messages:
        lines.append(f"### {_role_label(message.role)}")
        if message.timestamp:
            lines.append(f"*{message.timestamp}*")
        lines.append("")
        lines.append(message.content)
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("_Exported with llm-chat-log (Asdale Dynamics, LLC)._")
    return "\n".join(lines)


def export(chat: Chat, path: str | Path, format: str = "json") -> None:
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    fmt = format.lower()
    if fmt == "json":
        content = to_json(chat)
    elif fmt == "md" or fmt == "markdown":
        content = to_markdown(chat)
    else:
        raise ValueError(f"unsupported export format: {format!r}")
    output.write_text(content, encoding="utf-8")
