"""NASA-FIRMS/firms integration for OKTIMAS.

NASA-FIRMS/firms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NASA-FIRMS/firms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NASA_FIRMS_FIRMS_URL',)
_NASA_FIRMS_FIRMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NASA_FIRMS_FIRMS_ENDPOINT = _val
        break
_NASA_FIRMS_FIRMS_AVAILABLE = bool(_NASA_FIRMS_FIRMS_ENDPOINT)
_NASA_FIRMS_FIRMS_IMPORT_ERROR = None if _NASA_FIRMS_FIRMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NASA-FIRMS/firms adapter"
)


_logger = logging.getLogger("oktimas.nasa_firms_firms")


def is_nasa_firms_firms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NASA_FIRMS_FIRMS_AVAILABLE


def nasa_firms_firms_memory_add(text: str, namespace: str = "nasa_firms_firms") -> str:
    """Store a note in the OKTIMAS memory layer under the NASA-FIRMS/firms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nasa_firms_firms_memory_search(query: str, namespace: str = "nasa_firms_firms", k: int = 3) -> list:
    """Search OKTIMAS memory for NASA-FIRMS/firms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nasa_firms_firms_get_info() -> dict:
    """Return NASA-FIRMS/firms integration info for discovery/registry."""
    return {
        "name": "NASA-FIRMS/firms",
        "repo": "https://github.com/NASA-FIRMS/firms",
        "license": "unverified",
        "kind": "adapter",
        "available": _NASA_FIRMS_FIRMS_AVAILABLE,
        "load_error": _NASA_FIRMS_FIRMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nasa_firms_firms_available",
            "nasa_firms_firms_memory_add",
            "nasa_firms_firms_memory_search",
        ],
    }


__all__ = [
    "is_nasa_firms_firms_available",
    "nasa_firms_firms_memory_add",
    "nasa_firms_firms_memory_search",
    "nasa_firms_firms_get_info",
]

if _NASA_FIRMS_FIRMS_AVAILABLE:
    _logger.info("NASA-FIRMS/firms adapter configured")
else:
    _logger.debug("NASA-FIRMS/firms adapter not configured")
