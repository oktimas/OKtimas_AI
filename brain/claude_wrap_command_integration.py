"""Claude-Wrap-Command integration for OKTIMAS.

Claude-Wrap-Command (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ceoguy/claude-wrap-command

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_WRAP_COMMAND_URL',)
_CLAUDE_WRAP_COMMAND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_WRAP_COMMAND_ENDPOINT = _val
        break
_CLAUDE_WRAP_COMMAND_AVAILABLE = bool(_CLAUDE_WRAP_COMMAND_ENDPOINT)
_CLAUDE_WRAP_COMMAND_IMPORT_ERROR = None if _CLAUDE_WRAP_COMMAND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude-Wrap-Command adapter"
)


_logger = logging.getLogger("oktimas.claude_wrap_command")


def is_claude_wrap_command_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_WRAP_COMMAND_AVAILABLE


def claude_wrap_command_memory_add(text: str, namespace: str = "claude_wrap_command") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude-Wrap-Command namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_wrap_command_memory_search(query: str, namespace: str = "claude_wrap_command", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude-Wrap-Command notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_wrap_command_get_info() -> dict:
    """Return Claude-Wrap-Command integration info for discovery/registry."""
    return {
        "name": "Claude-Wrap-Command",
        "repo": "https://github.com/ceoguy/claude-wrap-command",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_WRAP_COMMAND_AVAILABLE,
        "load_error": _CLAUDE_WRAP_COMMAND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_wrap_command_available",
            "claude_wrap_command_memory_add",
            "claude_wrap_command_memory_search",
        ],
    }


__all__ = [
    "is_claude_wrap_command_available",
    "claude_wrap_command_memory_add",
    "claude_wrap_command_memory_search",
    "claude_wrap_command_get_info",
]

if _CLAUDE_WRAP_COMMAND_AVAILABLE:
    _logger.info("Claude-Wrap-Command adapter configured")
else:
    _logger.debug("Claude-Wrap-Command adapter not configured")
