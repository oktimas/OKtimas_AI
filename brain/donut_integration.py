"""Donut integration for OKTIMAS.

Donut (unverified) [663] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/clovaai/donut

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DONUT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DONUT_ENDPOINT = _val
        break
_DONUT_AVAILABLE = bool(_DONUT_ENDPOINT)
_DONUT_IMPORT_ERROR = None if _DONUT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Donut adapter"
)


_logger = logging.getLogger("oktimas.donut")


def is_donut_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DONUT_AVAILABLE


def donut_memory_add(text: str, namespace: str = "donut") -> str:
    """Store a note in the OKTIMAS memory layer under the Donut namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def donut_memory_search(query: str, namespace: str = "donut", k: int = 3) -> list:
    """Search OKTIMAS memory for Donut notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def donut_get_info() -> dict:
    """Return Donut integration info for discovery/registry."""
    return {
        "name": "Donut",
        "repo": "https://github.com/clovaai/donut",
        "license": "unverified",
        "kind": "adapter",
        "available": _DONUT_AVAILABLE,
        "load_error": _DONUT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_donut_available",
            "donut_memory_add",
            "donut_memory_search",
        ],
    }


__all__ = [
    "is_donut_available",
    "donut_memory_add",
    "donut_memory_search",
    "donut_get_info",
]

if _DONUT_AVAILABLE:
    _logger.info("Donut adapter configured")
else:
    _logger.debug("Donut adapter not configured")
