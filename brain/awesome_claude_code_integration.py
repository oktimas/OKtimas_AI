"""Awesome Claude Code integration for OKTIMAS.

Awesome Claude Code (unverified) [345] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hesreallyhim/awesome-claude-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_CLAUDE_CODE_DIR',)
_AWESOME_CLAUDE_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_CLAUDE_CODE_ENDPOINT = _val
        break
_AWESOME_CLAUDE_CODE_AVAILABLE = bool(_AWESOME_CLAUDE_CODE_ENDPOINT)
_AWESOME_CLAUDE_CODE_IMPORT_ERROR = None if _AWESOME_CLAUDE_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Awesome Claude Code adapter"
)


_logger = logging.getLogger("oktimas.awesome_claude_code")


def is_awesome_claude_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_CLAUDE_CODE_AVAILABLE


def awesome_claude_code_memory_add(text: str, namespace: str = "awesome_claude_code") -> str:
    """Store a note in the OKTIMAS memory layer under the Awesome Claude Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_claude_code_memory_search(query: str, namespace: str = "awesome_claude_code", k: int = 3) -> list:
    """Search OKTIMAS memory for Awesome Claude Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_claude_code_get_info() -> dict:
    """Return Awesome Claude Code integration info for discovery/registry."""
    return {
        "name": "Awesome Claude Code",
        "repo": "https://github.com/hesreallyhim/awesome-claude-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_CLAUDE_CODE_AVAILABLE,
        "load_error": _AWESOME_CLAUDE_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_claude_code_available",
            "awesome_claude_code_memory_add",
            "awesome_claude_code_memory_search",
        ],
    }


__all__ = [
    "is_awesome_claude_code_available",
    "awesome_claude_code_memory_add",
    "awesome_claude_code_memory_search",
    "awesome_claude_code_get_info",
]

if _AWESOME_CLAUDE_CODE_AVAILABLE:
    _logger.info("Awesome Claude Code adapter configured")
else:
    _logger.debug("Awesome Claude Code adapter not configured")
