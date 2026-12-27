"""Claude-Subconscious integration for OKTIMAS.

Claude-Subconscious (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/letta-ai/claude-subconscious

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_SUBCONSCIOUS_URL',)
_CLAUDE_SUBCONSCIOUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_SUBCONSCIOUS_ENDPOINT = _val
        break
_CLAUDE_SUBCONSCIOUS_AVAILABLE = bool(_CLAUDE_SUBCONSCIOUS_ENDPOINT)
_CLAUDE_SUBCONSCIOUS_IMPORT_ERROR = None if _CLAUDE_SUBCONSCIOUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Claude-Subconscious adapter"
)


_logger = logging.getLogger("oktimas.claude_subconscious")


def is_claude_subconscious_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_SUBCONSCIOUS_AVAILABLE


def claude_subconscious_memory_add(text: str, namespace: str = "claude_subconscious") -> str:
    """Store a note in the OKTIMAS memory layer under the Claude-Subconscious namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_subconscious_memory_search(query: str, namespace: str = "claude_subconscious", k: int = 3) -> list:
    """Search OKTIMAS memory for Claude-Subconscious notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_subconscious_get_info() -> dict:
    """Return Claude-Subconscious integration info for discovery/registry."""
    return {
        "name": "Claude-Subconscious",
        "repo": "https://github.com/letta-ai/claude-subconscious",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_SUBCONSCIOUS_AVAILABLE,
        "load_error": _CLAUDE_SUBCONSCIOUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_subconscious_available",
            "claude_subconscious_memory_add",
            "claude_subconscious_memory_search",
        ],
    }


__all__ = [
    "is_claude_subconscious_available",
    "claude_subconscious_memory_add",
    "claude_subconscious_memory_search",
    "claude_subconscious_get_info",
]

if _CLAUDE_SUBCONSCIOUS_AVAILABLE:
    _logger.info("Claude-Subconscious adapter configured")
else:
    _logger.debug("Claude-Subconscious adapter not configured")
