"""Kozea/Radicale integration for OKTIMAS.

Kozea/Radicale (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Kozea/Radicale

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KOZEA_RADICALE_URL',)
_KOZEA_RADICALE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOZEA_RADICALE_ENDPOINT = _val
        break
_KOZEA_RADICALE_AVAILABLE = bool(_KOZEA_RADICALE_ENDPOINT)
_KOZEA_RADICALE_IMPORT_ERROR = None if _KOZEA_RADICALE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kozea/Radicale adapter"
)


_logger = logging.getLogger("oktimas.kozea_radicale")


def is_kozea_radicale_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOZEA_RADICALE_AVAILABLE


def kozea_radicale_memory_add(text: str, namespace: str = "kozea_radicale") -> str:
    """Store a note in the OKTIMAS memory layer under the Kozea/Radicale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kozea_radicale_memory_search(query: str, namespace: str = "kozea_radicale", k: int = 3) -> list:
    """Search OKTIMAS memory for Kozea/Radicale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kozea_radicale_get_info() -> dict:
    """Return Kozea/Radicale integration info for discovery/registry."""
    return {
        "name": "Kozea/Radicale",
        "repo": "https://github.com/Kozea/Radicale",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOZEA_RADICALE_AVAILABLE,
        "load_error": _KOZEA_RADICALE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kozea_radicale_available",
            "kozea_radicale_memory_add",
            "kozea_radicale_memory_search",
        ],
    }


__all__ = [
    "is_kozea_radicale_available",
    "kozea_radicale_memory_add",
    "kozea_radicale_memory_search",
    "kozea_radicale_get_info",
]

if _KOZEA_RADICALE_AVAILABLE:
    _logger.info("Kozea/Radicale adapter configured")
else:
    _logger.debug("Kozea/Radicale adapter not configured")
