"""Agentless integration for OKTIMAS.

Agentless (unverified) [468] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenAutoCoder/Agentless

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTLESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTLESS_ENDPOINT = _val
        break
_AGENTLESS_AVAILABLE = bool(_AGENTLESS_ENDPOINT)
_AGENTLESS_IMPORT_ERROR = None if _AGENTLESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentless adapter"
)


_logger = logging.getLogger("oktimas.agentless")


def is_agentless_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTLESS_AVAILABLE


def agentless_memory_add(text: str, namespace: str = "agentless") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentless namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentless_memory_search(query: str, namespace: str = "agentless", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentless notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentless_get_info() -> dict:
    """Return Agentless integration info for discovery/registry."""
    return {
        "name": "Agentless",
        "repo": "https://github.com/OpenAutoCoder/Agentless",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTLESS_AVAILABLE,
        "load_error": _AGENTLESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentless_available",
            "agentless_memory_add",
            "agentless_memory_search",
        ],
    }


__all__ = [
    "is_agentless_available",
    "agentless_memory_add",
    "agentless_memory_search",
    "agentless_get_info",
]

if _AGENTLESS_AVAILABLE:
    _logger.info("Agentless adapter configured")
else:
    _logger.debug("Agentless adapter not configured")
