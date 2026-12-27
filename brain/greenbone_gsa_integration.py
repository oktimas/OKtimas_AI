"""greenbone/gsa integration for OKTIMAS.

greenbone/gsa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/greenbone/gsa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREENBONE_GSA_URL',)
_GREENBONE_GSA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREENBONE_GSA_ENDPOINT = _val
        break
_GREENBONE_GSA_AVAILABLE = bool(_GREENBONE_GSA_ENDPOINT)
_GREENBONE_GSA_IMPORT_ERROR = None if _GREENBONE_GSA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the greenbone/gsa adapter"
)


_logger = logging.getLogger("oktimas.greenbone_gsa")


def is_greenbone_gsa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREENBONE_GSA_AVAILABLE


def greenbone_gsa_memory_add(text: str, namespace: str = "greenbone_gsa") -> str:
    """Store a note in the OKTIMAS memory layer under the greenbone/gsa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def greenbone_gsa_memory_search(query: str, namespace: str = "greenbone_gsa", k: int = 3) -> list:
    """Search OKTIMAS memory for greenbone/gsa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def greenbone_gsa_get_info() -> dict:
    """Return greenbone/gsa integration info for discovery/registry."""
    return {
        "name": "greenbone/gsa",
        "repo": "https://github.com/greenbone/gsa",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREENBONE_GSA_AVAILABLE,
        "load_error": _GREENBONE_GSA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_greenbone_gsa_available",
            "greenbone_gsa_memory_add",
            "greenbone_gsa_memory_search",
        ],
    }


__all__ = [
    "is_greenbone_gsa_available",
    "greenbone_gsa_memory_add",
    "greenbone_gsa_memory_search",
    "greenbone_gsa_get_info",
]

if _GREENBONE_GSA_AVAILABLE:
    _logger.info("greenbone/gsa adapter configured")
else:
    _logger.debug("greenbone/gsa adapter not configured")
