"""SeeClick integration for OKTIMAS.

SeeClick (unverified) [4] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/njucckevin/SeeClick

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEECLICK_URL',)
_SEECLICK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEECLICK_ENDPOINT = _val
        break
_SEECLICK_AVAILABLE = bool(_SEECLICK_ENDPOINT)
_SEECLICK_IMPORT_ERROR = None if _SEECLICK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SeeClick adapter"
)


_logger = logging.getLogger("oktimas.seeclick")


def is_seeclick_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEECLICK_AVAILABLE


def seeclick_memory_add(text: str, namespace: str = "seeclick") -> str:
    """Store a note in the OKTIMAS memory layer under the SeeClick namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seeclick_memory_search(query: str, namespace: str = "seeclick", k: int = 3) -> list:
    """Search OKTIMAS memory for SeeClick notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seeclick_get_info() -> dict:
    """Return SeeClick integration info for discovery/registry."""
    return {
        "name": "SeeClick",
        "repo": "https://github.com/njucckevin/SeeClick",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEECLICK_AVAILABLE,
        "load_error": _SEECLICK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seeclick_available",
            "seeclick_memory_add",
            "seeclick_memory_search",
        ],
    }


__all__ = [
    "is_seeclick_available",
    "seeclick_memory_add",
    "seeclick_memory_search",
    "seeclick_get_info",
]

if _SEECLICK_AVAILABLE:
    _logger.info("SeeClick adapter configured")
else:
    _logger.debug("SeeClick adapter not configured")
