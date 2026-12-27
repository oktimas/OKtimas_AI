"""plate integration for OKTIMAS.

plate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/udecode/plate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLATE_URL',)
_PLATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLATE_ENDPOINT = _val
        break
_PLATE_AVAILABLE = bool(_PLATE_ENDPOINT)
_PLATE_IMPORT_ERROR = None if _PLATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the plate adapter"
)


_logger = logging.getLogger("oktimas.plate")


def is_plate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLATE_AVAILABLE


def plate_memory_add(text: str, namespace: str = "plate") -> str:
    """Store a note in the OKTIMAS memory layer under the plate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plate_memory_search(query: str, namespace: str = "plate", k: int = 3) -> list:
    """Search OKTIMAS memory for plate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plate_get_info() -> dict:
    """Return plate integration info for discovery/registry."""
    return {
        "name": "plate",
        "repo": "https://github.com/udecode/plate",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLATE_AVAILABLE,
        "load_error": _PLATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plate_available",
            "plate_memory_add",
            "plate_memory_search",
        ],
    }


__all__ = [
    "is_plate_available",
    "plate_memory_add",
    "plate_memory_search",
    "plate_get_info",
]

if _PLATE_AVAILABLE:
    _logger.info("plate adapter configured")
else:
    _logger.debug("plate adapter not configured")
