"""R2R integration for OKTIMAS.

R2R (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sciphi-ai/r2r

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R2R_URL',)
_R2R_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R2R_ENDPOINT = _val
        break
_R2R_AVAILABLE = bool(_R2R_ENDPOINT)
_R2R_IMPORT_ERROR = None if _R2R_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the R2R adapter"
)


_logger = logging.getLogger("oktimas.r2r")


def is_r2r_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R2R_AVAILABLE


def r2r_memory_add(text: str, namespace: str = "r2r") -> str:
    """Store a note in the OKTIMAS memory layer under the R2R namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r2r_memory_search(query: str, namespace: str = "r2r", k: int = 3) -> list:
    """Search OKTIMAS memory for R2R notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r2r_get_info() -> dict:
    """Return R2R integration info for discovery/registry."""
    return {
        "name": "R2R",
        "repo": "https://github.com/sciphi-ai/r2r",
        "license": "unverified",
        "kind": "adapter",
        "available": _R2R_AVAILABLE,
        "load_error": _R2R_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r2r_available",
            "r2r_memory_add",
            "r2r_memory_search",
        ],
    }


__all__ = [
    "is_r2r_available",
    "r2r_memory_add",
    "r2r_memory_search",
    "r2r_get_info",
]

if _R2R_AVAILABLE:
    _logger.info("R2R adapter configured")
else:
    _logger.debug("R2R adapter not configured")
