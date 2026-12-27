"""mapillary/OpenSfM integration for OKTIMAS.

mapillary/OpenSfM (unverified) [1271] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mapillary/OpenSfM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSFM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSFM_ENDPOINT = _val
        break
_OPENSFM_AVAILABLE = bool(_OPENSFM_ENDPOINT)
_OPENSFM_IMPORT_ERROR = None if _OPENSFM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mapillary/OpenSfM adapter"
)


_logger = logging.getLogger("oktimas.opensfm")


def is_opensfm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSFM_AVAILABLE


def opensfm_memory_add(text: str, namespace: str = "opensfm") -> str:
    """Store a note in the OKTIMAS memory layer under the mapillary/OpenSfM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensfm_memory_search(query: str, namespace: str = "opensfm", k: int = 3) -> list:
    """Search OKTIMAS memory for mapillary/OpenSfM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensfm_get_info() -> dict:
    """Return mapillary/OpenSfM integration info for discovery/registry."""
    return {
        "name": "mapillary/OpenSfM",
        "repo": "https://github.com/mapillary/OpenSfM",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSFM_AVAILABLE,
        "load_error": _OPENSFM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensfm_available",
            "opensfm_memory_add",
            "opensfm_memory_search",
        ],
    }


__all__ = [
    "is_opensfm_available",
    "opensfm_memory_add",
    "opensfm_memory_search",
    "opensfm_get_info",
]

if _OPENSFM_AVAILABLE:
    _logger.info("mapillary/OpenSfM adapter configured")
else:
    _logger.debug("mapillary/OpenSfM adapter not configured")
