"""Claude Squad integration for OKTIMAS.

Claude Squad (unverified) [303] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smtg-ai/claude-squad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_SQUAD_URL',)
_CLAUDE_SQUAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_SQUAD_ENDPOINT = _val
        break
_CLAUDE_SQUAD_AVAILABLE = bool(_CLAUDE_SQUAD_ENDPOINT)
_CLAUDE_SQUAD_IMPORT_ERROR = None if _CLAUDE_SQUAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude Squad adapter"
)


_logger = logging.getLogger("oktimas.claude_squad")


def is_claude_squad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_SQUAD_AVAILABLE


def claude_squad_memory_add(text: str, namespace: str = "claude_squad") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude Squad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_squad_memory_search(query: str, namespace: str = "claude_squad", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude Squad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_squad_get_info() -> dict:
    """Return Claude Squad integration info for discovery/registry."""
    return {
        "name": "Claude Squad",
        "repo": "https://github.com/smtg-ai/claude-squad",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_SQUAD_AVAILABLE,
        "load_error": _CLAUDE_SQUAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_squad_available",
            "claude_squad_memory_add",
            "claude_squad_memory_search",
        ],
    }


__all__ = [
    "is_claude_squad_available",
    "claude_squad_memory_add",
    "claude_squad_memory_search",
    "claude_squad_get_info",
]

if _CLAUDE_SQUAD_AVAILABLE:
    _logger.info("Claude Squad adapter configured")
else:
    _logger.debug("Claude Squad adapter not configured")
