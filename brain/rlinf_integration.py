"""RLinf integration for OKTIMAS.

RLinf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rlinf/rlinf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RLINF_URL',)
_RLINF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RLINF_ENDPOINT = _val
        break
_RLINF_AVAILABLE = bool(_RLINF_ENDPOINT)
_RLINF_IMPORT_ERROR = None if _RLINF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RLinf adapter"
)


_logger = logging.getLogger("oktimas.rlinf")


def is_rlinf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RLINF_AVAILABLE


def rlinf_memory_add(text: str, namespace: str = "rlinf") -> str:
    """Store a note in the OKTIMAS memory layer under the RLinf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rlinf_memory_search(query: str, namespace: str = "rlinf", k: int = 3) -> list:
    """Search OKTIMAS memory for RLinf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rlinf_get_info() -> dict:
    """Return RLinf integration info for discovery/registry."""
    return {
        "name": "RLinf",
        "repo": "https://github.com/rlinf/rlinf",
        "license": "unverified",
        "kind": "adapter",
        "available": _RLINF_AVAILABLE,
        "load_error": _RLINF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rlinf_available",
            "rlinf_memory_add",
            "rlinf_memory_search",
        ],
    }


__all__ = [
    "is_rlinf_available",
    "rlinf_memory_add",
    "rlinf_memory_search",
    "rlinf_get_info",
]

if _RLINF_AVAILABLE:
    _logger.info("RLinf adapter configured")
else:
    _logger.debug("RLinf adapter not configured")
