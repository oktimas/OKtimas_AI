"""open-agents integration for OKTIMAS.

open-agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel-labs/open-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_AGENTS_URL',)
_OPEN_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_AGENTS_ENDPOINT = _val
        break
_OPEN_AGENTS_AVAILABLE = bool(_OPEN_AGENTS_ENDPOINT)
_OPEN_AGENTS_IMPORT_ERROR = None if _OPEN_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-agents adapter"
)


_logger = logging.getLogger("oktimas.open_agents")


def is_open_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_AGENTS_AVAILABLE


def open_agents_memory_add(text: str, namespace: str = "open_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the open-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_agents_memory_search(query: str, namespace: str = "open_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for open-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_agents_get_info() -> dict:
    """Return open-agents integration info for discovery/registry."""
    return {
        "name": "open-agents",
        "repo": "https://github.com/vercel-labs/open-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_AGENTS_AVAILABLE,
        "load_error": _OPEN_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_agents_available",
            "open_agents_memory_add",
            "open_agents_memory_search",
        ],
    }


__all__ = [
    "is_open_agents_available",
    "open_agents_memory_add",
    "open_agents_memory_search",
    "open_agents_get_info",
]

if _OPEN_AGENTS_AVAILABLE:
    _logger.info("open-agents adapter configured")
else:
    _logger.debug("open-agents adapter not configured")
