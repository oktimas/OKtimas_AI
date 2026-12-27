"""MASt3R integration for OKTIMAS.

MASt3R (unverified) [150] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/naver/mast3r

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAST3R_URL',)
_MAST3R_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAST3R_ENDPOINT = _val
        break
_MAST3R_AVAILABLE = bool(_MAST3R_ENDPOINT)
_MAST3R_IMPORT_ERROR = None if _MAST3R_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MASt3R adapter"
)


_logger = logging.getLogger("oktimas.mast3r")


def is_mast3r_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAST3R_AVAILABLE


def mast3r_memory_add(text: str, namespace: str = "mast3r") -> str:
    """Store a note in the OKTIMAS memory layer under the MASt3R namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mast3r_memory_search(query: str, namespace: str = "mast3r", k: int = 3) -> list:
    """Search OKTIMAS memory for MASt3R notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mast3r_get_info() -> dict:
    """Return MASt3R integration info for discovery/registry."""
    return {
        "name": "MASt3R",
        "repo": "https://github.com/naver/mast3r",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAST3R_AVAILABLE,
        "load_error": _MAST3R_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mast3r_available",
            "mast3r_memory_add",
            "mast3r_memory_search",
        ],
    }


__all__ = [
    "is_mast3r_available",
    "mast3r_memory_add",
    "mast3r_memory_search",
    "mast3r_get_info",
]

if _MAST3R_AVAILABLE:
    _logger.info("MASt3R adapter configured")
else:
    _logger.debug("MASt3R adapter not configured")
