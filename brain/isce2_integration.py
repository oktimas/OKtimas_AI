"""isce-framework/isce2 integration for OKTIMAS.

isce-framework/isce2 (unverified) [1289] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/isce-framework/isce2

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ISCE2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISCE2_ENDPOINT = _val
        break
_ISCE2_AVAILABLE = bool(_ISCE2_ENDPOINT)
_ISCE2_IMPORT_ERROR = None if _ISCE2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the isce-framework/isce2 adapter"
)


_logger = logging.getLogger("oktimas.isce2")


def is_isce2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISCE2_AVAILABLE


def isce2_memory_add(text: str, namespace: str = "isce2") -> str:
    """Store a note in the OKTIMAS memory layer under the isce-framework/isce2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def isce2_memory_search(query: str, namespace: str = "isce2", k: int = 3) -> list:
    """Search OKTIMAS memory for isce-framework/isce2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def isce2_get_info() -> dict:
    """Return isce-framework/isce2 integration info for discovery/registry."""
    return {
        "name": "isce-framework/isce2",
        "repo": "https://github.com/isce-framework/isce2",
        "license": "unverified",
        "kind": "adapter",
        "available": _ISCE2_AVAILABLE,
        "load_error": _ISCE2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_isce2_available",
            "isce2_memory_add",
            "isce2_memory_search",
        ],
    }


__all__ = [
    "is_isce2_available",
    "isce2_memory_add",
    "isce2_memory_search",
    "isce2_get_info",
]

if _ISCE2_AVAILABLE:
    _logger.info("isce-framework/isce2 adapter configured")
else:
    _logger.debug("isce-framework/isce2 adapter not configured")
