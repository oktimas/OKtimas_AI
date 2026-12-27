"""Bruno integration for OKTIMAS.

Bruno (unverified) [537] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/usebruno/bruno

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BRUNO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BRUNO_ENDPOINT = _val
        break
_BRUNO_AVAILABLE = bool(_BRUNO_ENDPOINT)
_BRUNO_IMPORT_ERROR = None if _BRUNO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bruno adapter"
)


_logger = logging.getLogger("oktimas.bruno")


def is_bruno_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BRUNO_AVAILABLE


def bruno_memory_add(text: str, namespace: str = "bruno") -> str:
    """Store a note in the OKTIMAS memory layer under the Bruno namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bruno_memory_search(query: str, namespace: str = "bruno", k: int = 3) -> list:
    """Search OKTIMAS memory for Bruno notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bruno_get_info() -> dict:
    """Return Bruno integration info for discovery/registry."""
    return {
        "name": "Bruno",
        "repo": "https://github.com/usebruno/bruno",
        "license": "unverified",
        "kind": "adapter",
        "available": _BRUNO_AVAILABLE,
        "load_error": _BRUNO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bruno_available",
            "bruno_memory_add",
            "bruno_memory_search",
        ],
    }


__all__ = [
    "is_bruno_available",
    "bruno_memory_add",
    "bruno_memory_search",
    "bruno_get_info",
]

if _BRUNO_AVAILABLE:
    _logger.info("Bruno adapter configured")
else:
    _logger.debug("Bruno adapter not configured")
