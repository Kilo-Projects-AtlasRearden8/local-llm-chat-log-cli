# llm-chat-log

Local-first CLI to archive, search, and export your LLM chats from any
OpenAI-compatible endpoint (default: Ollama) into local JSON or Markdown.
No API keys, no accounts, nothing leaves your machine.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io) — beginner-friendly
AI education, books, and practical local-first tools. Part of Dylan Asdale's
work making AI approachable "like a friend would": plain English, step by step,
never condescending.

## What it does

- **send** a message to your LLM endpoint and archive the reply locally
- **list** archived chats, newest first
- **show** a saved conversation in full
- **search** your archived chats by keyword
- **export** any chat to JSON or Markdown for backup, publishing, or quoting
- **config**ure your default endpoint and model

The default endpoint is Ollama (`http://localhost:11434/v1`). Point it at any
OpenAI-compatible API instead with `--endpoint` or the `LLM_CHAT_LOG_ENDPOINT`
environment variable. Everything is stored as plain JSON files under
`~/.local/share/llm-chat-log` (or `--data-dir`).

## Install

```bash
pip install .
```

This creates the `llm-chat-log` command. Or run straight from source:

```bash
PYTHONPATH=src python3 -m llm_chat_log.cli --help
```

Python 3.9+ required. No third-party dependencies — standard library only.

## Quick start

```bash
# Configure your endpoint and model once (optional)
llm-chat-log config --set-endpoint http://localhost:11434/v1
llm-chat-log config --set-model llama3.2

# Send a message and archive the reply
llm-chat-log send --model llama3.2 --message "Explain MCP like I'm a beginner"

# List your archived chats
llm-chat-log list

# Show one chat
llm-chat-log show <chat-id>

# Search your chats
llm-chat-log search "MCP"

# Export to Markdown or JSON
llm-chat-log export <chat-id> --format md --output my-chat.md
llm-chat-log export <chat-id> --format json --output my-chat.json
```

`llm-chat-log send` without `--model` uses your configured default model, the
`LLM_CHAT_LOG_MODEL` environment variable, or errors with a helpful hint.

## Tests

```bash
python3 -m pytest
```

Tests run against a mock endpoint (stdlib HTTP server) — no keys, no network,
no real LLM required.

## Local-first & privacy

Chats live only on your machine as JSON files. This tool never phones home,
never requires an API key, and never shares your conversations. If you're using
Ollama, both the model and your data stay local.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About

Asdale Dynamics, LLC (Indiana, formed Oct 2026) is Dylan Asdale's LLC for
beginner-friendly AI education: books, guides, and open-source tools you can
actually use. Dylan is a registered nurse turned AI author; his book *The
Massive AI Manual* and hub site dylanasdale.github.io explain AI plainly,
step by step. Healthcare content is education only, never medical advice.
