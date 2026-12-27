"""EverOS integration for OKTIMAS.

EverOS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EverMind-AI/EverOS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVEROS_URL',)
_EVEROS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVEROS_ENDPOINT = _val
        break
_EVEROS_AVAILABLE = bool(_EVEROS_ENDPOINT)
_EVEROS_IMPORT_ERROR = None if _EVEROS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EverOS adapter"
)


_logger = logging.getLogger("oktimas.everos")


def is_everos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVEROS_AVAILABLE


def everos_memory_add(text: str, namespace: str = "everos") -> str:
    """Store a note in the OKTIMAS memory layer under the EverOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def everos_memory_search(query: str, namespace: str = "everos", k: int = 3) -> list:
    """Search OKTIMAS memory for EverOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def everos_get_info() -> dict:
    """Return EverOS integration info for discovery/registry."""
    return {
        "name": "EverOS",
        "repo": "https://github.com/EverMind-AI/EverOS",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVEROS_AVAILABLE,
        "load_error": _EVEROS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_everos_available",
            "everos_memory_add",
            "everos_memory_search",
        ],
    }


__all__ = [
    "is_everos_available",
    "everos_memory_add",
    "everos_memory_search",
    "everos_get_info",
]

if _EVEROS_AVAILABLE:
    _logger.info("EverOS adapter configured")
else:
    _logger.debug("EverOS adapter not configured")
