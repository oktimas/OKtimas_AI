"""TRELLIS integration for OKTIMAS.

TRELLIS (unverified) [577] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/TRELLIS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRELLIS_URL',)
_TRELLIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRELLIS_ENDPOINT = _val
        break
_TRELLIS_AVAILABLE = bool(_TRELLIS_ENDPOINT)
_TRELLIS_IMPORT_ERROR = None if _TRELLIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TRELLIS adapter"
)


_logger = logging.getLogger("oktimas.trellis")


def is_trellis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRELLIS_AVAILABLE


def trellis_memory_add(text: str, namespace: str = "trellis") -> str:
    """Store a note in the OKTIMAS memory layer under the TRELLIS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trellis_memory_search(query: str, namespace: str = "trellis", k: int = 3) -> list:
    """Search OKTIMAS memory for TRELLIS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trellis_get_info() -> dict:
    """Return TRELLIS integration info for discovery/registry."""
    return {
        "name": "TRELLIS",
        "repo": "https://github.com/microsoft/TRELLIS",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRELLIS_AVAILABLE,
        "load_error": _TRELLIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trellis_available",
            "trellis_memory_add",
            "trellis_memory_search",
        ],
    }


__all__ = [
    "is_trellis_available",
    "trellis_memory_add",
    "trellis_memory_search",
    "trellis_get_info",
]

if _TRELLIS_AVAILABLE:
    _logger.info("TRELLIS adapter configured")
else:
    _logger.debug("TRELLIS adapter not configured")
