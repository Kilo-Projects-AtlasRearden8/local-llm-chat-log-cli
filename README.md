# llm-chat-log

A friendly, local-first command-line tool to save, search, and export your
conversations with local LLMs — from Ollama or any OpenAI-compatible endpoint —
into plain JSON or Markdown files on your own computer.

No API keys. No accounts. Nothing leaves your machine.

Built by [Asdale Dynamics, LLC](https://dylanasdale.github.io) — beginner-friendly
AI education, books, and practical tools you can actually use. Part of Dylan
Asdale's work making AI approachable "like a friend would": plain English, step
by step, never condescending.

## What it does

`llm-chat-log` helps you keep a personal archive of your LLM conversations:

- **send** — type a message, send it to your LLM, and save both your message and the reply
- **list** — see all your saved chats, newest first
- **show** — read back any saved conversation in full
- **search** — find past chats by keyword
- **export** — save a chat as Markdown (great for quoting or publishing) or JSON (great for backups)
- **config** — remember your preferred endpoint and model so you don't have to type them every time
- **models** — see which models are available on your endpoint

## Who this is for

If you run Ollama (or another local LLM) and want to keep a searchable,
exportable record of your chats without sending your data anywhere, this tool
is for you. It's written for beginners: no programming needed, plain commands,
and everything stays on your computer.

## Install

You need Python 3.9 or newer. No extra packages to install — just the standard
library.

```bash
pip install .
```

This creates the `llm-chat-log` command. Or run it straight from this folder:

```bash
PYTHONPATH=src python3 -m llm_chat_log --help
```

## Step-by-step quick start

### 1. Make sure your LLM endpoint is running

The default endpoint is Ollama at `http://localhost:11434/v1`. If you have
Ollama installed and running, you're ready to go. Not sure? Try:

```bash
ollama serve
```

in another terminal, then pull a model:

```bash
ollama pull llama3.2
```

### 2. Tell `llm-chat-log` your endpoint and model (optional but handy)

```bash
llm-chat-log config --set-endpoint http://localhost:11434/v1
llm-chat-log config --set-model llama3.2
```

You can skip this and pass `--endpoint` and `--model` on each command instead.

### 3. Send your first message and save the reply

```bash
llm-chat-log send --message "Explain MCP like I'm a beginner"
```

You'll see the model's reply printed on screen, and the whole conversation is
saved to a JSON file on your computer.

### 4. Look back at your chats

```bash
# See all saved chats
llm-chat-log list

# Read one chat back (replace <chat-id> with an ID from the list)
llm-chat-log show <chat-id>

# Search for a chat about a topic
llm-chat-log search "MCP"

# Save a chat as Markdown to share or quote
llm-chat-log export <chat-id> --format md --output my-chat.md

# Save a chat as JSON for safekeeping
llm-chat-log export <chat-id> --format json --output my-chat.json
```

### 5. See what models are available

```bash
llm-chat-log models
```

## Where your chats live

Everything is stored as plain JSON files on your machine. By default they go
into `~/.local/share/llm-chat-log` (or `~/Library/Application Support/llm-chat-log`
on macOS). You can use `--data-dir` to put them somewhere else, like a USB
drive or a synced folder.

Your chats are yours. They never leave your computer, and this tool never
phones home or asks for an API key.

## Running the tests

```bash
python3 -m pytest
```

Tests use a mock endpoint — no API keys, no network, no real LLM needed.

## License

MIT. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## About Asdale Dynamics, LLC

Asdale Dynamics, LLC (Indiana, formed October 2026) is Dylan Asdale's company
for beginner-friendly AI education: books, guides, and open-source tools. Dylan
is a registered nurse turned AI author. His book *The Massive AI Manual* and his
hub site dylanasdale.github.io explain AI plainly, step by step — like a friend
would. Healthcare content is education only, never medical advice.
