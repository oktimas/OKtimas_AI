"""FreeScout integration for OKTIMAS.

FreeScout (unverified) [686] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freescout-help-desk/freescout

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREESCOUT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREESCOUT_ENDPOINT = _val
        break
_FREESCOUT_AVAILABLE = bool(_FREESCOUT_ENDPOINT)
_FREESCOUT_IMPORT_ERROR = None if _FREESCOUT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeScout adapter"
)


_logger = logging.getLogger("oktimas.freescout")


def is_freescout_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREESCOUT_AVAILABLE


def freescout_memory_add(text: str, namespace: str = "freescout") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeScout namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freescout_memory_search(query: str, namespace: str = "freescout", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeScout notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freescout_get_info() -> dict:
    """Return FreeScout integration info for discovery/registry."""
    return {
        "name": "FreeScout",
        "repo": "https://github.com/freescout-help-desk/freescout",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREESCOUT_AVAILABLE,
        "load_error": _FREESCOUT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freescout_available",
            "freescout_memory_add",
            "freescout_memory_search",
        ],
    }


__all__ = [
    "is_freescout_available",
    "freescout_memory_add",
    "freescout_memory_search",
    "freescout_get_info",
]

if _FREESCOUT_AVAILABLE:
    _logger.info("FreeScout adapter configured")
else:
    _logger.debug("FreeScout adapter not configured")
