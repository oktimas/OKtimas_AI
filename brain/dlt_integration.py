"""dlt integration for OKTIMAS.

dlt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dlt-hub/dlt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DLT_URL',)
_DLT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DLT_ENDPOINT = _val
        break
_DLT_AVAILABLE = bool(_DLT_ENDPOINT)
_DLT_IMPORT_ERROR = None if _DLT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dlt adapter"
)


_logger = logging.getLogger("oktimas.dlt")


def is_dlt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DLT_AVAILABLE


def dlt_memory_add(text: str, namespace: str = "dlt") -> str:
    """Store a note in the OKTIMAS memory layer under the dlt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dlt_memory_search(query: str, namespace: str = "dlt", k: int = 3) -> list:
    """Search OKTIMAS memory for dlt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dlt_get_info() -> dict:
    """Return dlt integration info for discovery/registry."""
    return {
        "name": "dlt",
        "repo": "https://github.com/dlt-hub/dlt",
        "license": "unverified",
        "kind": "adapter",
        "available": _DLT_AVAILABLE,
        "load_error": _DLT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dlt_available",
            "dlt_memory_add",
            "dlt_memory_search",
        ],
    }


__all__ = [
    "is_dlt_available",
    "dlt_memory_add",
    "dlt_memory_search",
    "dlt_get_info",
]

if _DLT_AVAILABLE:
    _logger.info("dlt adapter configured")
else:
    _logger.debug("dlt adapter not configured")
