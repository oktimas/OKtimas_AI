"""SAPIEN integration for OKTIMAS.

SAPIEN (unverified) [537] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/haosulab/SAPIEN

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAPIEN_URL',)
_SAPIEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAPIEN_ENDPOINT = _val
        break
_SAPIEN_AVAILABLE = bool(_SAPIEN_ENDPOINT)
_SAPIEN_IMPORT_ERROR = None if _SAPIEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SAPIEN adapter"
)


_logger = logging.getLogger("oktimas.sapien")


def is_sapien_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAPIEN_AVAILABLE


def sapien_memory_add(text: str, namespace: str = "sapien") -> str:
    """Store a note in the OKTIMAS memory layer under the SAPIEN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sapien_memory_search(query: str, namespace: str = "sapien", k: int = 3) -> list:
    """Search OKTIMAS memory for SAPIEN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sapien_get_info() -> dict:
    """Return SAPIEN integration info for discovery/registry."""
    return {
        "name": "SAPIEN",
        "repo": "https://github.com/haosulab/SAPIEN",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAPIEN_AVAILABLE,
        "load_error": _SAPIEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sapien_available",
            "sapien_memory_add",
            "sapien_memory_search",
        ],
    }


__all__ = [
    "is_sapien_available",
    "sapien_memory_add",
    "sapien_memory_search",
    "sapien_get_info",
]

if _SAPIEN_AVAILABLE:
    _logger.info("SAPIEN adapter configured")
else:
    _logger.debug("SAPIEN adapter not configured")
