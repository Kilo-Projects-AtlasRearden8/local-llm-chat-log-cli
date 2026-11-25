"""Command-line interface for llm-chat-log."""

from __future__ import annotations

import argparse
import os
import sys
import uuid
from pathlib import Path

from . import __version__
from .client import DEFAULT_ENDPOINT, ChatClient, ChatClientError
from .config import (
    DEFAULT_MODEL,
    config_path,
    load_config,
    resolve_endpoint,
    resolve_model,
    save_config,
)
from .export import export
from .models import Chat
from .search import search
from .storage import ChatStore


def _store_for(data_dir: str | None) -> ChatStore:
    if data_dir:
        return ChatStore(data_dir)
    xdg = os.environ.get("XDG_DATA_HOME")
    base = Path(xdg) if xdg else Path.home() / ".local" / "share"
    return ChatStore(base / "llm-chat-log")


def _print(text: str = "") -> None:
    print(text)


def cmd_send(args: argparse.Namespace) -> int:
    endpoint = resolve_endpoint(args.endpoint)
    model = resolve_model(args.model)
    if not model:
        _print("Error: no model specified. Use --model or set a default model with 'llm-chat-log config'.")
        return 2
    client = ChatClient(base_url=endpoint, timeout=args.timeout)
    messages = [{"role": "user", "content": args.message}]
    try:
        response = client.chat(model=model, messages=messages)
    except ChatClientError as exc:
        _print(f"Error: could not reach {endpoint} ({exc})")
        _print("Hint: Is Ollama running? Try 'ollama serve' or check your --endpoint.")
        return 1
    reply = client.assistant_reply(response)
    store = _store_for(args.data_dir)
    existing = store.get(args.chat_id) if args.chat_id else None
    if existing:
        chat = existing
        chat.add_message("user", args.message)
        if reply:
            chat.add_message("assistant", reply)
    else:
        chat = Chat(
            id=args.chat_id or uuid.uuid4().hex,
            title=args.title or args.message.splitlines()[0][:60] or "Untitled chat",
            model=model,
            endpoint=endpoint,
        )
        chat.add_message("user", args.message)
        if reply:
            chat.add_message("assistant", reply)
    store.save(chat)
    _print(f"Saved chat {chat.id}")
    if reply:
        _print("")
        _print(reply)
    else:
        _print("(no reply received from endpoint)")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    store = _store_for(args.data_dir)
    chats = store.list()
    if not chats:
        _print("No archived chats yet.")
        _print("Send your first one: llm-chat-log send --model llama3.2 --message 'Hello'")
        return 0
    _print("Archived chats (newest first):")
    _print("")
    for chat in chats:
        _print(f"  {chat.id}  {chat.model}  {chat.title}")
        _print(f"      updated: {chat.updated_at}  messages: {len(chat.messages)}")
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    store = _store_for(args.data_dir)
    chat = store.get(args.chat_id)
    if chat is None:
        _print(f"Error: chat {args.chat_id} not found.")
        return 1
    _print(f"# {chat.title or 'Untitled'}")
    _print(f"ID: {chat.id}")
    _print(f"Model: {chat.model}")
    _print(f"Endpoint: {chat.endpoint}")
    _print(f"Created: {chat.created_at}")
    _print(f"Updated: {chat.updated_at}")
    _print("")
    for message in chat.messages:
        label = {"user": "You", "assistant": "Assistant", "system": "System"}.get(
            message.role, message.role
        )
        _print(f"--- {label} ({message.timestamp}) ---")
        _print(message.content)
        _print("")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    store = _store_for(args.data_dir)
    results = search(store.list(), args.query)
    if not results:
        _print(f"No chats matched '{args.query}'.")
        return 0
    _print(f"Chats matching '{args.query}' (newest first):")
    _print("")
    for result in results:
        chat = result.chat
        _print(f"  {chat.id}  {chat.title}")
        for match in result.matches[:2]:
            _print(f"      {match}")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    store = _store_for(args.data_dir)
    chat = store.get(args.chat_id)
    if chat is None:
        _print(f"Error: chat {args.chat_id} not found.")
        return 1
    output = args.output
    if not output:
        suffix = ".json" if args.format == "json" else ".md"
        output = f"{chat.id}{suffix}"
    try:
        export(chat, output, format=args.format)
    except ValueError as exc:
        _print(f"Error: {exc}")
        return 2
    _print(f"Exported {chat.id} to {output} ({args.format})")
    return 0


def cmd_delete(args: argparse.Namespace) -> int:
    store = _store_for(args.data_dir)
    if store.delete(args.chat_id):
        _print(f"Deleted chat {args.chat_id}.")
        return 0
    _print(f"Error: chat {args.chat_id} not found.")
    return 1


def cmd_models(args: argparse.Namespace) -> int:
    endpoint = resolve_endpoint(args.endpoint)
    client = ChatClient(base_url=endpoint, timeout=args.timeout)
    try:
        models = client.list_models()
    except ChatClientError as exc:
        _print(f"Error: could not reach {endpoint} ({exc})")
        _print("Hint: Is Ollama running? Try 'ollama serve' or check your --endpoint.")
        return 1
    if not models:
        _print("No models found on this endpoint.")
        return 0
    _print(f"Models available on {endpoint}:")
    _print("")
    for model in models:
        name = model.get("id") or model.get("name") or model.get("model") or str(model)
        _print(f"  {name}")
    return 0


def cmd_config(args: argparse.Namespace) -> int:
    config = load_config()
    if args.set_endpoint:
        config["endpoint"] = args.set_endpoint
        save_config(config)
        _print(f"Default endpoint set to {args.set_endpoint}")
        return 0
    if args.set_model:
        config["model"] = args.set_model
        save_config(config)
        _print(f"Default model set to {args.set_model}")
        return 0
    _print("Current configuration:")
    _print(f"  endpoint: {config.get('endpoint', DEFAULT_ENDPOINT)}")
    _print(f"  model: {config.get('model', DEFAULT_MODEL or '(none)')}")
    _print(f"  config file: {config_path()}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="llm-chat-log",
        description=(
            "Archive, search, and export local LLM chats from OpenAI-compatible "
            "endpoints (default Ollama). Local-first: everything stays on your machine."
        ),
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--data-dir",
        help="Directory for archived chats (default: ~/.local/share/llm-chat-log)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=30.0,
        help="HTTP timeout in seconds (default: 30)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    p_send = sub.add_parser("send", help="Send a message to the endpoint and archive the reply")
    p_send.add_argument("--message", required=True, help="Message to send")
    p_send.add_argument("--model", help="Model to use (default from config/env)")
    p_send.add_argument("--endpoint", help="Endpoint URL (default from config/env)")
    p_send.add_argument("--title", help="Title for a new chat")
    p_send.add_argument("--chat-id", help="Append to an existing chat by ID")
    p_send.set_defaults(func=cmd_send)

    p_list = sub.add_parser("list", help="List archived chats")
    p_list.set_defaults(func=cmd_list)

    p_show = sub.add_parser("show", help="Show an archived chat")
    p_show.add_argument("chat_id", help="Chat ID")
    p_show.set_defaults(func=cmd_show)

    p_search = sub.add_parser("search", help="Search archived chats")
    p_search.add_argument("query", help="Search text")
    p_search.set_defaults(func=cmd_search)

    p_export = sub.add_parser("export", help="Export a chat to JSON or Markdown")
    p_export.add_argument("chat_id", help="Chat ID")
    p_export.add_argument("--format", choices=["json", "md", "markdown"], default="json")
    p_export.add_argument("--output", help="Output file path")
    p_export.set_defaults(func=cmd_export)

    p_delete = sub.add_parser("delete", help="Delete an archived chat")
    p_delete.add_argument("chat_id", help="Chat ID")
    p_delete.set_defaults(func=cmd_delete)

    p_config = sub.add_parser("config", help="Show or set configuration")
    p_config.add_argument("--set-endpoint", metavar="URL")
    p_config.add_argument("--set-model", metavar="MODEL")
    p_config.set_defaults(func=cmd_config)

    p_models = sub.add_parser("models", help="List models available on the endpoint")
    p_models.add_argument("--endpoint", help="Endpoint URL (default from config/env)")
    p_models.set_defaults(func=cmd_models)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
