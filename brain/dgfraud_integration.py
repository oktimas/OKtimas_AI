"""DGFraud integration for OKTIMAS.

DGFraud (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/safe-graph/dgfraud

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DGFRAUD_URL',)
_DGFRAUD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DGFRAUD_ENDPOINT = _val
        break
_DGFRAUD_AVAILABLE = bool(_DGFRAUD_ENDPOINT)
_DGFRAUD_IMPORT_ERROR = None if _DGFRAUD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DGFraud adapter"
)


_logger = logging.getLogger("oktimas.dgfraud")


def is_dgfraud_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DGFRAUD_AVAILABLE


def dgfraud_memory_add(text: str, namespace: str = "dgfraud") -> str:
    """Store a note in the OKTIMAS memory layer under the DGFraud namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dgfraud_memory_search(query: str, namespace: str = "dgfraud", k: int = 3) -> list:
    """Search OKTIMAS memory for DGFraud notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dgfraud_get_info() -> dict:
    """Return DGFraud integration info for discovery/registry."""
    return {
        "name": "DGFraud",
        "repo": "https://github.com/safe-graph/dgfraud",
        "license": "unverified",
        "kind": "adapter",
        "available": _DGFRAUD_AVAILABLE,
        "load_error": _DGFRAUD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dgfraud_available",
            "dgfraud_memory_add",
            "dgfraud_memory_search",
        ],
    }


__all__ = [
    "is_dgfraud_available",
    "dgfraud_memory_add",
    "dgfraud_memory_search",
    "dgfraud_get_info",
]

if _DGFRAUD_AVAILABLE:
    _logger.info("DGFraud adapter configured")
else:
    _logger.debug("DGFraud adapter not configured")
