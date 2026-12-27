"""Agents integration for OKTIMAS.

Agents (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/getstream/agents

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GETSTREAM_AGENTS_URL',)
_GETSTREAM_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GETSTREAM_AGENTS_ENDPOINT = _val
        break
_GETSTREAM_AGENTS_AVAILABLE = bool(_GETSTREAM_AGENTS_ENDPOINT)
_GETSTREAM_AGENTS_IMPORT_ERROR = None if _GETSTREAM_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agents adapter"
)


_logger = logging.getLogger("oktimas.getstream_agents")


def is_getstream_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GETSTREAM_AGENTS_AVAILABLE


def getstream_agents_memory_add(text: str, namespace: str = "getstream_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def getstream_agents_memory_search(query: str, namespace: str = "getstream_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def getstream_agents_get_info() -> dict:
    """Return Agents integration info for discovery/registry."""
    return {
        "name": "Agents",
        "repo": "https://github.com/getstream/agents",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GETSTREAM_AGENTS_AVAILABLE,
        "load_error": _GETSTREAM_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_getstream_agents_available",
            "getstream_agents_memory_add",
            "getstream_agents_memory_search",
        ],
    }


__all__ = [
    "is_getstream_agents_available",
    "getstream_agents_memory_add",
    "getstream_agents_memory_search",
    "getstream_agents_get_info",
]

if _GETSTREAM_AGENTS_AVAILABLE:
    _logger.info("Agents adapter configured")
else:
    _logger.debug("Agents adapter not configured")
