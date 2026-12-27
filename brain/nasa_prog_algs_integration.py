"""NASA prog_algs integration for OKTIMAS.

NASA prog_algs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nasa/prog_algs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NASA_PROG_ALGS_URL',)
_NASA_PROG_ALGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NASA_PROG_ALGS_ENDPOINT = _val
        break
_NASA_PROG_ALGS_AVAILABLE = bool(_NASA_PROG_ALGS_ENDPOINT)
_NASA_PROG_ALGS_IMPORT_ERROR = None if _NASA_PROG_ALGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NASA prog_algs adapter"
)


_logger = logging.getLogger("oktimas.nasa_prog_algs")


def is_nasa_prog_algs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NASA_PROG_ALGS_AVAILABLE


def nasa_prog_algs_memory_add(text: str, namespace: str = "nasa_prog_algs") -> str:
    """Store a note in the OKTIMAS memory layer under the NASA prog_algs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nasa_prog_algs_memory_search(query: str, namespace: str = "nasa_prog_algs", k: int = 3) -> list:
    """Search OKTIMAS memory for NASA prog_algs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nasa_prog_algs_get_info() -> dict:
    """Return NASA prog_algs integration info for discovery/registry."""
    return {
        "name": "NASA prog_algs",
        "repo": "https://github.com/nasa/prog_algs",
        "license": "unverified",
        "kind": "adapter",
        "available": _NASA_PROG_ALGS_AVAILABLE,
        "load_error": _NASA_PROG_ALGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nasa_prog_algs_available",
            "nasa_prog_algs_memory_add",
            "nasa_prog_algs_memory_search",
        ],
    }


__all__ = [
    "is_nasa_prog_algs_available",
    "nasa_prog_algs_memory_add",
    "nasa_prog_algs_memory_search",
    "nasa_prog_algs_get_info",
]

if _NASA_PROG_ALGS_AVAILABLE:
    _logger.info("NASA prog_algs adapter configured")
else:
    _logger.debug("NASA prog_algs adapter not configured")
