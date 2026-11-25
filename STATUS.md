# STATUS

## What was built

`llm-chat-log` — a local-first Python CLI to archive, search, and export LLM
chats from any OpenAI-compatible endpoint (default Ollama), into local JSON or
Markdown files. No API keys, no accounts, nothing leaves your machine. Built
for Asdale Dynamics, LLC (Dylan Asdale, Indiana, formed Oct 2026) as a
beginner-friendly, plain-English local-LLM utility.

Project layout:

```
pyproject.toml          # packaging, console script `llm-chat-log`, requires Python >=3.9
src/llm_chat_log/
  __init__.py           # version
  client.py             # stdlib urllib client for /models and /chat/completions
  config.py             # endpoint/model resolution: CLI flag > env > config file > default
  models.py             # Chat and Message dataclasses with to_dict/from_dict
  search.py             # case-insensitive search over titles and message content
  storage.py            # atomic JSON file store, one file per chat
  export.py             # JSON and Markdown export
  cli.py                # send, list, show, search, export, delete, config
tests/                  # 22 tests, mock stdlib HTTP endpoint, no keys
LICENSE                 # MIT, Copyright (c) 2026 Asdale Dynamics, LLC
README.md               # usage guide, credits Asdale Dynamics, LLC
STATUS.md               # this file
```

## How to run it

```bash
# From source (no install needed)
PYTHONPATH=src python3 -m llm_chat_log.cli --help

# Or install
pip install .
llm-chat-log --version

# Configure defaults (optional)
llm-chat-log config --set-endpoint http://localhost:11434/v1
llm-chat-log config --set-model llama3.2

# Send a message and archive the reply
llm-chat-log send --model llama3.2 --message "Explain MCP like I'm a beginner"

# List / show / search / export
llm-chat-log list
llm-chat-log show <chat-id>
llm-chat-log search "MCP"
llm-chat-log export <chat-id> --format md --output chat.md

# Help
llm-chat-log --help
llm-chat-log send --help
```

Configuration precedence: `--endpoint`/`--model` flags >
`LLM_CHAT_LOG_ENDPOINT`/`LLM_CHAT_LOG_MODEL` env vars >
`~/.config/llm-chat-log/config.json` > defaults (Ollama at
`http://localhost:11434/v1`). Chats are stored under
`~/.local/share/llm-chat-log` (or `--data-dir`).

## Verification results

- `python3 -m pytest`: **22 passed** — client (mock endpoint), storage,
  search, export, and full CLI flows (send/list/show/search/export/config)
  against a mock stdlib HTTP server; no keys, no network.
- `ruff check src tests`: **All checks passed** (0 errors).
- `mypy src`: **Success: no issues found** (8 source files).
- `python3 -m py_compile` on all modules: OK.
- Installed via `pip install -e .` into a venv; `llm-chat-log --version`,
  `llm-chat-log config`, and the unreachable-endpoint error path all work.

## Known gaps

- No conversation resume/multi-turn memory beyond storing what you send — each
  `send` posts only the current message unless `--chat-id` appends to an
  existing saved chat; the tool does not fetch history from the endpoint.
- No streaming support; replies are read as a single response.
- One JSON file per chat; no index/database, fine for personal-scale use.
- Default Ollama endpoint assumed local (`localhost:11434`); remote endpoints
  work if they are OpenAI-compatible.
- Markdown export is a plain transcript; no frontmatter or citations.
- Not yet tested on Windows; paths use pathlib and should be portable.
