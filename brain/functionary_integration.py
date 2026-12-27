"""functionary integration for OKTIMAS.

functionary (MIT) [135] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MeetKai/functionary

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FUNCTIONARY_URL',)
_FUNCTIONARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FUNCTIONARY_ENDPOINT = _val
        break
_FUNCTIONARY_AVAILABLE = bool(_FUNCTIONARY_ENDPOINT)
_FUNCTIONARY_IMPORT_ERROR = None if _FUNCTIONARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the functionary adapter"
)


_logger = logging.getLogger("oktimas.functionary")


def is_functionary_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FUNCTIONARY_AVAILABLE


def functionary_memory_add(text: str, namespace: str = "functionary") -> str:
    """Store a note in the OKTIMAS memory layer under the functionary namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def functionary_memory_search(query: str, namespace: str = "functionary", k: int = 3) -> list:
    """Search OKTIMAS memory for functionary notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def functionary_get_info() -> dict:
    """Return functionary integration info for discovery/registry."""
    return {
        "name": "functionary",
        "repo": "https://github.com/MeetKai/functionary",
        "license": "MIT",
        "kind": "adapter",
        "available": _FUNCTIONARY_AVAILABLE,
        "load_error": _FUNCTIONARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_functionary_available",
            "functionary_memory_add",
            "functionary_memory_search",
        ],
    }


__all__ = [
    "is_functionary_available",
    "functionary_memory_add",
    "functionary_memory_search",
    "functionary_get_info",
]

if _FUNCTIONARY_AVAILABLE:
    _logger.info("functionary adapter configured")
else:
    _logger.debug("functionary adapter not configured")
