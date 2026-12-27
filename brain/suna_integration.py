"""Suna integration for OKTIMAS.

Suna (Apache-2.0) [B64] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kortix-ai/suna

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUNA_DIR',)
_SUNA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUNA_ENDPOINT = _val
        break
_SUNA_AVAILABLE = bool(_SUNA_ENDPOINT)
_SUNA_IMPORT_ERROR = None if _SUNA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Suna adapter"
)


_logger = logging.getLogger("oktimas.suna")


def is_suna_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUNA_AVAILABLE


def suna_memory_add(text: str, namespace: str = "suna") -> str:
    """Store a note in the OKTIMAS memory layer under the Suna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def suna_memory_search(query: str, namespace: str = "suna", k: int = 3) -> list:
    """Search OKTIMAS memory for Suna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def suna_get_info() -> dict:
    """Return Suna integration info for discovery/registry."""
    return {
        "name": "Suna",
        "repo": "https://github.com/kortix-ai/suna",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SUNA_AVAILABLE,
        "load_error": _SUNA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_suna_available",
            "suna_memory_add",
            "suna_memory_search",
        ],
    }


__all__ = [
    "is_suna_available",
    "suna_memory_add",
    "suna_memory_search",
    "suna_get_info",
]

if _SUNA_AVAILABLE:
    _logger.info("Suna adapter configured")
else:
    _logger.debug("Suna adapter not configured")
