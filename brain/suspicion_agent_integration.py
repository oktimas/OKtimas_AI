"""Suspicion Agent integration for OKTIMAS.

Suspicion Agent (unverified) [18] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CR-Gjx/Suspicion-Agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUSPICION_AGENT_URL',)
_SUSPICION_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUSPICION_AGENT_ENDPOINT = _val
        break
_SUSPICION_AGENT_AVAILABLE = bool(_SUSPICION_AGENT_ENDPOINT)
_SUSPICION_AGENT_IMPORT_ERROR = None if _SUSPICION_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Suspicion Agent adapter"
)


_logger = logging.getLogger("oktimas.suspicion_agent")


def is_suspicion_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUSPICION_AGENT_AVAILABLE


def suspicion_agent_memory_add(text: str, namespace: str = "suspicion_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Suspicion Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suspicion_agent_memory_search(query: str, namespace: str = "suspicion_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Suspicion Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suspicion_agent_get_info() -> dict:
    """Return Suspicion Agent integration info for discovery/registry."""
    return {
        "name": "Suspicion Agent",
        "repo": "https://github.com/CR-Gjx/Suspicion-Agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUSPICION_AGENT_AVAILABLE,
        "load_error": _SUSPICION_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_suspicion_agent_available",
            "suspicion_agent_memory_add",
            "suspicion_agent_memory_search",
        ],
    }


__all__ = [
    "is_suspicion_agent_available",
    "suspicion_agent_memory_add",
    "suspicion_agent_memory_search",
    "suspicion_agent_get_info",
]

if _SUSPICION_AGENT_AVAILABLE:
    _logger.info("Suspicion Agent adapter configured")
else:
    _logger.debug("Suspicion Agent adapter not configured")
