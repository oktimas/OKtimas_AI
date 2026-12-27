"""Claude-Code-Memory-Setup integration for OKTIMAS.

Claude-Code-Memory-Setup (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lucasrosati/claude-code-memory-setup

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_CODE_MEMORY_SETUP_URL',)
_CLAUDE_CODE_MEMORY_SETUP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_CODE_MEMORY_SETUP_ENDPOINT = _val
        break
_CLAUDE_CODE_MEMORY_SETUP_AVAILABLE = bool(_CLAUDE_CODE_MEMORY_SETUP_ENDPOINT)
_CLAUDE_CODE_MEMORY_SETUP_IMPORT_ERROR = None if _CLAUDE_CODE_MEMORY_SETUP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude-Code-Memory-Setup adapter"
)


_logger = logging.getLogger("oktimas.claude_code_memory_setup")


def is_claude_code_memory_setup_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_CODE_MEMORY_SETUP_AVAILABLE


def claude_code_memory_setup_memory_add(text: str, namespace: str = "claude_code_memory_setup") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude-Code-Memory-Setup namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_code_memory_setup_memory_search(query: str, namespace: str = "claude_code_memory_setup", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude-Code-Memory-Setup notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_code_memory_setup_get_info() -> dict:
    """Return Claude-Code-Memory-Setup integration info for discovery/registry."""
    return {
        "name": "Claude-Code-Memory-Setup",
        "repo": "https://github.com/lucasrosati/claude-code-memory-setup",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_CODE_MEMORY_SETUP_AVAILABLE,
        "load_error": _CLAUDE_CODE_MEMORY_SETUP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_code_memory_setup_available",
            "claude_code_memory_setup_memory_add",
            "claude_code_memory_setup_memory_search",
        ],
    }


__all__ = [
    "is_claude_code_memory_setup_available",
    "claude_code_memory_setup_memory_add",
    "claude_code_memory_setup_memory_search",
    "claude_code_memory_setup_get_info",
]

if _CLAUDE_CODE_MEMORY_SETUP_AVAILABLE:
    _logger.info("Claude-Code-Memory-Setup adapter configured")
else:
    _logger.debug("Claude-Code-Memory-Setup adapter not configured")
