"""claude-howto integration for OKTIMAS.

claude-howto (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/luongnv89/claude-howto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_HOWTO_URL',)
_CLAUDE_HOWTO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_HOWTO_ENDPOINT = _val
        break
_CLAUDE_HOWTO_AVAILABLE = bool(_CLAUDE_HOWTO_ENDPOINT)
_CLAUDE_HOWTO_IMPORT_ERROR = None if _CLAUDE_HOWTO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-howto adapter"
)


_logger = logging.getLogger("oktimas.claude_howto")


def is_claude_howto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_HOWTO_AVAILABLE


def claude_howto_memory_add(text: str, namespace: str = "claude_howto") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-howto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_howto_memory_search(query: str, namespace: str = "claude_howto", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-howto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_howto_get_info() -> dict:
    """Return claude-howto integration info for discovery/registry."""
    return {
        "name": "claude-howto",
        "repo": "https://github.com/luongnv89/claude-howto",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_HOWTO_AVAILABLE,
        "load_error": _CLAUDE_HOWTO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_howto_available",
            "claude_howto_memory_add",
            "claude_howto_memory_search",
        ],
    }


__all__ = [
    "is_claude_howto_available",
    "claude_howto_memory_add",
    "claude_howto_memory_search",
    "claude_howto_get_info",
]

if _CLAUDE_HOWTO_AVAILABLE:
    _logger.info("claude-howto adapter configured")
else:
    _logger.debug("claude-howto adapter not configured")
