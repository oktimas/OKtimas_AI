"""DataLine integration for OKTIMAS.

DataLine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ramiawar/dataline

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATALINE_URL',)
_DATALINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATALINE_ENDPOINT = _val
        break
_DATALINE_AVAILABLE = bool(_DATALINE_ENDPOINT)
_DATALINE_IMPORT_ERROR = None if _DATALINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DataLine adapter"
)


_logger = logging.getLogger("oktimas.dataline")


def is_dataline_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATALINE_AVAILABLE


def dataline_memory_add(text: str, namespace: str = "dataline") -> str:
    """Store a note in the OKTIMAS memory layer under the DataLine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dataline_memory_search(query: str, namespace: str = "dataline", k: int = 3) -> list:
    """Search OKTIMAS memory for DataLine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dataline_get_info() -> dict:
    """Return DataLine integration info for discovery/registry."""
    return {
        "name": "DataLine",
        "repo": "https://github.com/ramiawar/dataline",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATALINE_AVAILABLE,
        "load_error": _DATALINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dataline_available",
            "dataline_memory_add",
            "dataline_memory_search",
        ],
    }


__all__ = [
    "is_dataline_available",
    "dataline_memory_add",
    "dataline_memory_search",
    "dataline_get_info",
]

if _DATALINE_AVAILABLE:
    _logger.info("DataLine adapter configured")
else:
    _logger.debug("DataLine adapter not configured")
