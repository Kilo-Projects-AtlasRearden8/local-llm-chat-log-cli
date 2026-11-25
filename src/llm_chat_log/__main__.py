"""Allow running the package as a module: python -m llm_chat_log."""

from __future__ import annotations

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
