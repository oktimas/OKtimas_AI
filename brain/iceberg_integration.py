"""iceberg integration for OKTIMAS.

iceberg (unverified) [1384] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/iceberg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ICEBERG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ICEBERG_ENDPOINT = _val
        break
_ICEBERG_AVAILABLE = bool(_ICEBERG_ENDPOINT)
_ICEBERG_IMPORT_ERROR = None if _ICEBERG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iceberg adapter"
)


_logger = logging.getLogger("oktimas.iceberg")


def is_iceberg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ICEBERG_AVAILABLE


def iceberg_memory_add(text: str, namespace: str = "iceberg") -> str:
    """Store a note in the OKTIMAS memory layer under the iceberg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iceberg_memory_search(query: str, namespace: str = "iceberg", k: int = 3) -> list:
    """Search OKTIMAS memory for iceberg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iceberg_get_info() -> dict:
    """Return iceberg integration info for discovery/registry."""
    return {
        "name": "iceberg",
        "repo": "https://github.com/apache/iceberg",
        "license": "unverified",
        "kind": "adapter",
        "available": _ICEBERG_AVAILABLE,
        "load_error": _ICEBERG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iceberg_available",
            "iceberg_memory_add",
            "iceberg_memory_search",
        ],
    }


__all__ = [
    "is_iceberg_available",
    "iceberg_memory_add",
    "iceberg_memory_search",
    "iceberg_get_info",
]

if _ICEBERG_AVAILABLE:
    _logger.info("iceberg adapter configured")
else:
    _logger.debug("iceberg adapter not configured")
