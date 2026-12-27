"""Trae Agent integration for OKTIMAS.

Trae Agent (unverified) [302] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/trae-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRAE_AGENT_URL',)
_TRAE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRAE_AGENT_ENDPOINT = _val
        break
_TRAE_AGENT_AVAILABLE = bool(_TRAE_AGENT_ENDPOINT)
_TRAE_AGENT_IMPORT_ERROR = None if _TRAE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Trae Agent adapter"
)


_logger = logging.getLogger("oktimas.trae_agent")


def is_trae_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRAE_AGENT_AVAILABLE


def trae_agent_memory_add(text: str, namespace: str = "trae_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Trae Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trae_agent_memory_search(query: str, namespace: str = "trae_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Trae Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trae_agent_get_info() -> dict:
    """Return Trae Agent integration info for discovery/registry."""
    return {
        "name": "Trae Agent",
        "repo": "https://github.com/bytedance/trae-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRAE_AGENT_AVAILABLE,
        "load_error": _TRAE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trae_agent_available",
            "trae_agent_memory_add",
            "trae_agent_memory_search",
        ],
    }


__all__ = [
    "is_trae_agent_available",
    "trae_agent_memory_add",
    "trae_agent_memory_search",
    "trae_agent_get_info",
]

if _TRAE_AGENT_AVAILABLE:
    _logger.info("Trae Agent adapter configured")
else:
    _logger.debug("Trae Agent adapter not configured")
