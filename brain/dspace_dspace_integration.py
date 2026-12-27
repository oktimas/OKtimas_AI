"""DSpace/DSpace integration for OKTIMAS.

DSpace/DSpace (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DSpace/DSpace

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSPACE_DSPACE_URL',)
_DSPACE_DSPACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSPACE_DSPACE_ENDPOINT = _val
        break
_DSPACE_DSPACE_AVAILABLE = bool(_DSPACE_DSPACE_ENDPOINT)
_DSPACE_DSPACE_IMPORT_ERROR = None if _DSPACE_DSPACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DSpace/DSpace adapter"
)


_logger = logging.getLogger("oktimas.dspace_dspace")


def is_dspace_dspace_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSPACE_DSPACE_AVAILABLE


def dspace_dspace_memory_add(text: str, namespace: str = "dspace_dspace") -> str:
    """Store a note in the OKTIMAS memory layer under the DSpace/DSpace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dspace_dspace_memory_search(query: str, namespace: str = "dspace_dspace", k: int = 3) -> list:
    """Search OKTIMAS memory for DSpace/DSpace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dspace_dspace_get_info() -> dict:
    """Return DSpace/DSpace integration info for discovery/registry."""
    return {
        "name": "DSpace/DSpace",
        "repo": "https://github.com/DSpace/DSpace",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSPACE_DSPACE_AVAILABLE,
        "load_error": _DSPACE_DSPACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dspace_dspace_available",
            "dspace_dspace_memory_add",
            "dspace_dspace_memory_search",
        ],
    }


__all__ = [
    "is_dspace_dspace_available",
    "dspace_dspace_memory_add",
    "dspace_dspace_memory_search",
    "dspace_dspace_get_info",
]

if _DSPACE_DSPACE_AVAILABLE:
    _logger.info("DSpace/DSpace adapter configured")
else:
    _logger.debug("DSpace/DSpace adapter not configured")
