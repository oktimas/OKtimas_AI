"""ralph-claude-code integration for OKTIMAS.

ralph-claude-code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/frankbria/ralph-claude-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RALPH_CLAUDE_CODE_URL',)
_RALPH_CLAUDE_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RALPH_CLAUDE_CODE_ENDPOINT = _val
        break
_RALPH_CLAUDE_CODE_AVAILABLE = bool(_RALPH_CLAUDE_CODE_ENDPOINT)
_RALPH_CLAUDE_CODE_IMPORT_ERROR = None if _RALPH_CLAUDE_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ralph-claude-code adapter"
)


_logger = logging.getLogger("oktimas.ralph_claude_code")


def is_ralph_claude_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RALPH_CLAUDE_CODE_AVAILABLE


def ralph_claude_code_memory_add(text: str, namespace: str = "ralph_claude_code") -> str:
    """Store a note in the OKTIMAS memory layer under the ralph-claude-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ralph_claude_code_memory_search(query: str, namespace: str = "ralph_claude_code", k: int = 3) -> list:
    """Search OKTIMAS memory for ralph-claude-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ralph_claude_code_get_info() -> dict:
    """Return ralph-claude-code integration info for discovery/registry."""
    return {
        "name": "ralph-claude-code",
        "repo": "https://github.com/frankbria/ralph-claude-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _RALPH_CLAUDE_CODE_AVAILABLE,
        "load_error": _RALPH_CLAUDE_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ralph_claude_code_available",
            "ralph_claude_code_memory_add",
            "ralph_claude_code_memory_search",
        ],
    }


__all__ = [
    "is_ralph_claude_code_available",
    "ralph_claude_code_memory_add",
    "ralph_claude_code_memory_search",
    "ralph_claude_code_get_info",
]

if _RALPH_CLAUDE_CODE_AVAILABLE:
    _logger.info("ralph-claude-code adapter configured")
else:
    _logger.debug("ralph-claude-code adapter not configured")
