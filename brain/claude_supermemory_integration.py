"""Claude-Supermemory integration for OKTIMAS.

Claude-Supermemory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/supermemoryai/claude-supermemory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_SUPERMEMORY_URL',)
_CLAUDE_SUPERMEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_SUPERMEMORY_ENDPOINT = _val
        break
_CLAUDE_SUPERMEMORY_AVAILABLE = bool(_CLAUDE_SUPERMEMORY_ENDPOINT)
_CLAUDE_SUPERMEMORY_IMPORT_ERROR = None if _CLAUDE_SUPERMEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude-Supermemory adapter"
)


_logger = logging.getLogger("oktimas.claude_supermemory")


def is_claude_supermemory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_SUPERMEMORY_AVAILABLE


def claude_supermemory_memory_add(text: str, namespace: str = "claude_supermemory") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude-Supermemory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_supermemory_memory_search(query: str, namespace: str = "claude_supermemory", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude-Supermemory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_supermemory_get_info() -> dict:
    """Return Claude-Supermemory integration info for discovery/registry."""
    return {
        "name": "Claude-Supermemory",
        "repo": "https://github.com/supermemoryai/claude-supermemory",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_SUPERMEMORY_AVAILABLE,
        "load_error": _CLAUDE_SUPERMEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_supermemory_available",
            "claude_supermemory_memory_add",
            "claude_supermemory_memory_search",
        ],
    }


__all__ = [
    "is_claude_supermemory_available",
    "claude_supermemory_memory_add",
    "claude_supermemory_memory_search",
    "claude_supermemory_get_info",
]

if _CLAUDE_SUPERMEMORY_AVAILABLE:
    _logger.info("Claude-Supermemory adapter configured")
else:
    _logger.debug("Claude-Supermemory adapter not configured")
