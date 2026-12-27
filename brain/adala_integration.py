"""Adala integration for OKTIMAS.

Adala (Apache-2.0) [39] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HumanSignal/Adala

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADALA_URL',)
_ADALA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADALA_ENDPOINT = _val
        break
_ADALA_AVAILABLE = bool(_ADALA_ENDPOINT)
_ADALA_IMPORT_ERROR = None if _ADALA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Adala adapter"
)


_logger = logging.getLogger("oktimas.adala")


def is_adala_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADALA_AVAILABLE


def adala_memory_add(text: str, namespace: str = "adala") -> str:
    """Store a note in the OKTIMAS memory layer under the Adala namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adala_memory_search(query: str, namespace: str = "adala", k: int = 3) -> list:
    """Search OKTIMAS memory for Adala notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adala_get_info() -> dict:
    """Return Adala integration info for discovery/registry."""
    return {
        "name": "Adala",
        "repo": "https://github.com/HumanSignal/Adala",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ADALA_AVAILABLE,
        "load_error": _ADALA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adala_available",
            "adala_memory_add",
            "adala_memory_search",
        ],
    }


__all__ = [
    "is_adala_available",
    "adala_memory_add",
    "adala_memory_search",
    "adala_get_info",
]

if _ADALA_AVAILABLE:
    _logger.info("Adala adapter configured")
else:
    _logger.debug("Adala adapter not configured")
