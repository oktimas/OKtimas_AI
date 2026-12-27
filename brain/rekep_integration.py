"""ReKep integration for OKTIMAS.

ReKep (unverified) [523] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huangwl18/ReKep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REKEP_URL',)
_REKEP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REKEP_ENDPOINT = _val
        break
_REKEP_AVAILABLE = bool(_REKEP_ENDPOINT)
_REKEP_IMPORT_ERROR = None if _REKEP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ReKep adapter"
)


_logger = logging.getLogger("oktimas.rekep")


def is_rekep_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REKEP_AVAILABLE


def rekep_memory_add(text: str, namespace: str = "rekep") -> str:
    """Store a note in the OKTIMAS memory layer under the ReKep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rekep_memory_search(query: str, namespace: str = "rekep", k: int = 3) -> list:
    """Search OKTIMAS memory for ReKep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rekep_get_info() -> dict:
    """Return ReKep integration info for discovery/registry."""
    return {
        "name": "ReKep",
        "repo": "https://github.com/huangwl18/ReKep",
        "license": "unverified",
        "kind": "adapter",
        "available": _REKEP_AVAILABLE,
        "load_error": _REKEP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rekep_available",
            "rekep_memory_add",
            "rekep_memory_search",
        ],
    }


__all__ = [
    "is_rekep_available",
    "rekep_memory_add",
    "rekep_memory_search",
    "rekep_get_info",
]

if _REKEP_AVAILABLE:
    _logger.info("ReKep adapter configured")
else:
    _logger.debug("ReKep adapter not configured")
