"""Agenta integration for OKTIMAS.

Agenta (Apache-2.0) [B239] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Agenta-AI/agenta

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTA_BASE_URL',)
_AGENTA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTA_ENDPOINT = _val
        break
_AGENTA_AVAILABLE = bool(_AGENTA_ENDPOINT)
_AGENTA_IMPORT_ERROR = None if _AGENTA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agenta adapter"
)


_logger = logging.getLogger("oktimas.agenta")


def is_agenta_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTA_AVAILABLE


def agenta_memory_add(text: str, namespace: str = "agenta") -> str:
    """Store a note in the OKTIMAS memory layer under the Agenta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agenta_memory_search(query: str, namespace: str = "agenta", k: int = 3) -> list:
    """Search OKTIMAS memory for Agenta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agenta_get_info() -> dict:
    """Return Agenta integration info for discovery/registry."""
    return {
        "name": "Agenta",
        "repo": "https://github.com/Agenta-AI/agenta",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTA_AVAILABLE,
        "load_error": _AGENTA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agenta_available",
            "agenta_memory_add",
            "agenta_memory_search",
        ],
    }


__all__ = [
    "is_agenta_available",
    "agenta_memory_add",
    "agenta_memory_search",
    "agenta_get_info",
]

if _AGENTA_AVAILABLE:
    _logger.info("Agenta adapter configured")
else:
    _logger.debug("Agenta adapter not configured")
