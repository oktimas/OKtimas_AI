"""databerry integration for OKTIMAS.

databerry (unverified) [37] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gmpetrov/databerry

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATABERRY_URL',)
_DATABERRY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATABERRY_ENDPOINT = _val
        break
_DATABERRY_AVAILABLE = bool(_DATABERRY_ENDPOINT)
_DATABERRY_IMPORT_ERROR = None if _DATABERRY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the databerry adapter"
)


_logger = logging.getLogger("oktimas.databerry")


def is_databerry_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATABERRY_AVAILABLE


def databerry_memory_add(text: str, namespace: str = "databerry") -> str:
    """Store a note in the OKTIMAS memory layer under the databerry namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def databerry_memory_search(query: str, namespace: str = "databerry", k: int = 3) -> list:
    """Search OKTIMAS memory for databerry notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def databerry_get_info() -> dict:
    """Return databerry integration info for discovery/registry."""
    return {
        "name": "databerry",
        "repo": "https://github.com/gmpetrov/databerry",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATABERRY_AVAILABLE,
        "load_error": _DATABERRY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_databerry_available",
            "databerry_memory_add",
            "databerry_memory_search",
        ],
    }


__all__ = [
    "is_databerry_available",
    "databerry_memory_add",
    "databerry_memory_search",
    "databerry_get_info",
]

if _DATABERRY_AVAILABLE:
    _logger.info("databerry adapter configured")
else:
    _logger.debug("databerry adapter not configured")
