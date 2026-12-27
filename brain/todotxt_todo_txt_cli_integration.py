"""todotxt/todo.txt-cli integration for OKTIMAS.

todotxt/todo.txt-cli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/todotxt/todo.txt-cli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TODOTXT_TODO_TXT_CLI_URL',)
_TODOTXT_TODO_TXT_CLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TODOTXT_TODO_TXT_CLI_ENDPOINT = _val
        break
_TODOTXT_TODO_TXT_CLI_AVAILABLE = bool(_TODOTXT_TODO_TXT_CLI_ENDPOINT)
_TODOTXT_TODO_TXT_CLI_IMPORT_ERROR = None if _TODOTXT_TODO_TXT_CLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the todotxt/todo.txt-cli adapter"
)


_logger = logging.getLogger("oktimas.todotxt_todo_txt_cli")


def is_todotxt_todo_txt_cli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TODOTXT_TODO_TXT_CLI_AVAILABLE


def todotxt_todo_txt_cli_memory_add(text: str, namespace: str = "todotxt_todo_txt_cli") -> str:
    """Store a note in the OKTIMAS memory layer under the todotxt/todo.txt-cli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def todotxt_todo_txt_cli_memory_search(query: str, namespace: str = "todotxt_todo_txt_cli", k: int = 3) -> list:
    """Search OKTIMAS memory for todotxt/todo.txt-cli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def todotxt_todo_txt_cli_get_info() -> dict:
    """Return todotxt/todo.txt-cli integration info for discovery/registry."""
    return {
        "name": "todotxt/todo.txt-cli",
        "repo": "https://github.com/todotxt/todo.txt-cli",
        "license": "unverified",
        "kind": "adapter",
        "available": _TODOTXT_TODO_TXT_CLI_AVAILABLE,
        "load_error": _TODOTXT_TODO_TXT_CLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_todotxt_todo_txt_cli_available",
            "todotxt_todo_txt_cli_memory_add",
            "todotxt_todo_txt_cli_memory_search",
        ],
    }


__all__ = [
    "is_todotxt_todo_txt_cli_available",
    "todotxt_todo_txt_cli_memory_add",
    "todotxt_todo_txt_cli_memory_search",
    "todotxt_todo_txt_cli_get_info",
]

if _TODOTXT_TODO_TXT_CLI_AVAILABLE:
    _logger.info("todotxt/todo.txt-cli adapter configured")
else:
    _logger.debug("todotxt/todo.txt-cli adapter not configured")
