"""wshobson agents integration for OKTIMAS.

wshobson agents (unverified) [627] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wshobson/agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WSHOBSON_AGENTS_URL',)
_WSHOBSON_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WSHOBSON_AGENTS_ENDPOINT = _val
        break
_WSHOBSON_AGENTS_AVAILABLE = bool(_WSHOBSON_AGENTS_ENDPOINT)
_WSHOBSON_AGENTS_IMPORT_ERROR = None if _WSHOBSON_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wshobson agents adapter"
)


_logger = logging.getLogger("oktimas.wshobson_agents")


def is_wshobson_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WSHOBSON_AGENTS_AVAILABLE


def wshobson_agents_memory_add(text: str, namespace: str = "wshobson_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the wshobson agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wshobson_agents_memory_search(query: str, namespace: str = "wshobson_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for wshobson agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wshobson_agents_get_info() -> dict:
    """Return wshobson agents integration info for discovery/registry."""
    return {
        "name": "wshobson agents",
        "repo": "https://github.com/wshobson/agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _WSHOBSON_AGENTS_AVAILABLE,
        "load_error": _WSHOBSON_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wshobson_agents_available",
            "wshobson_agents_memory_add",
            "wshobson_agents_memory_search",
        ],
    }


__all__ = [
    "is_wshobson_agents_available",
    "wshobson_agents_memory_add",
    "wshobson_agents_memory_search",
    "wshobson_agents_get_info",
]

if _WSHOBSON_AGENTS_AVAILABLE:
    _logger.info("wshobson agents adapter configured")
else:
    _logger.debug("wshobson agents adapter not configured")
