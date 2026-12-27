"""ioos/gliderpy integration for OKTIMAS.

ioos/gliderpy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ioos/gliderpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IOOS_GLIDERPY_URL',)
_IOOS_GLIDERPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IOOS_GLIDERPY_ENDPOINT = _val
        break
_IOOS_GLIDERPY_AVAILABLE = bool(_IOOS_GLIDERPY_ENDPOINT)
_IOOS_GLIDERPY_IMPORT_ERROR = None if _IOOS_GLIDERPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ioos/gliderpy adapter"
)


_logger = logging.getLogger("oktimas.ioos_gliderpy")


def is_ioos_gliderpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IOOS_GLIDERPY_AVAILABLE


def ioos_gliderpy_memory_add(text: str, namespace: str = "ioos_gliderpy") -> str:
    """Store a note in the OKTIMAS memory layer under the ioos/gliderpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ioos_gliderpy_memory_search(query: str, namespace: str = "ioos_gliderpy", k: int = 3) -> list:
    """Search OKTIMAS memory for ioos/gliderpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ioos_gliderpy_get_info() -> dict:
    """Return ioos/gliderpy integration info for discovery/registry."""
    return {
        "name": "ioos/gliderpy",
        "repo": "https://github.com/ioos/gliderpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _IOOS_GLIDERPY_AVAILABLE,
        "load_error": _IOOS_GLIDERPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ioos_gliderpy_available",
            "ioos_gliderpy_memory_add",
            "ioos_gliderpy_memory_search",
        ],
    }


__all__ = [
    "is_ioos_gliderpy_available",
    "ioos_gliderpy_memory_add",
    "ioos_gliderpy_memory_search",
    "ioos_gliderpy_get_info",
]

if _IOOS_GLIDERPY_AVAILABLE:
    _logger.info("ioos/gliderpy adapter configured")
else:
    _logger.debug("ioos/gliderpy adapter not configured")
