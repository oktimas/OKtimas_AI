"""open-claude-cowork integration for OKTIMAS.

open-claude-cowork (MIT) [86] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/composio-community/open-claude-cowork

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_CLAUDE_COWORK_URL',)
_OPEN_CLAUDE_COWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_CLAUDE_COWORK_ENDPOINT = _val
        break
_OPEN_CLAUDE_COWORK_AVAILABLE = bool(_OPEN_CLAUDE_COWORK_ENDPOINT)
_OPEN_CLAUDE_COWORK_IMPORT_ERROR = None if _OPEN_CLAUDE_COWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-claude-cowork adapter"
)


_logger = logging.getLogger("oktimas.open_claude_cowork")


def is_open_claude_cowork_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_CLAUDE_COWORK_AVAILABLE


def open_claude_cowork_memory_add(text: str, namespace: str = "open_claude_cowork") -> str:
    """Store a note in the OKTIMAS memory layer under the open-claude-cowork namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_claude_cowork_memory_search(query: str, namespace: str = "open_claude_cowork", k: int = 3) -> list:
    """Search OKTIMAS memory for open-claude-cowork notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_claude_cowork_get_info() -> dict:
    """Return open-claude-cowork integration info for discovery/registry."""
    return {
        "name": "open-claude-cowork",
        "repo": "https://github.com/composio-community/open-claude-cowork",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPEN_CLAUDE_COWORK_AVAILABLE,
        "load_error": _OPEN_CLAUDE_COWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_claude_cowork_available",
            "open_claude_cowork_memory_add",
            "open_claude_cowork_memory_search",
        ],
    }


__all__ = [
    "is_open_claude_cowork_available",
    "open_claude_cowork_memory_add",
    "open_claude_cowork_memory_search",
    "open_claude_cowork_get_info",
]

if _OPEN_CLAUDE_COWORK_AVAILABLE:
    _logger.info("open-claude-cowork adapter configured")
else:
    _logger.debug("open-claude-cowork adapter not configured")
