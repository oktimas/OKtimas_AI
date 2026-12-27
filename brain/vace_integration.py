"""VACE integration for OKTIMAS.

VACE (unverified) [566] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ali-vilab/VACE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VACE_URL',)
_VACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VACE_ENDPOINT = _val
        break
_VACE_AVAILABLE = bool(_VACE_ENDPOINT)
_VACE_IMPORT_ERROR = None if _VACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VACE adapter"
)


_logger = logging.getLogger("oktimas.vace")


def is_vace_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VACE_AVAILABLE


def vace_memory_add(text: str, namespace: str = "vace") -> str:
    """Store a note in the OKTIMAS memory layer under the VACE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vace_memory_search(query: str, namespace: str = "vace", k: int = 3) -> list:
    """Search OKTIMAS memory for VACE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vace_get_info() -> dict:
    """Return VACE integration info for discovery/registry."""
    return {
        "name": "VACE",
        "repo": "https://github.com/ali-vilab/VACE",
        "license": "unverified",
        "kind": "adapter",
        "available": _VACE_AVAILABLE,
        "load_error": _VACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vace_available",
            "vace_memory_add",
            "vace_memory_search",
        ],
    }


__all__ = [
    "is_vace_available",
    "vace_memory_add",
    "vace_memory_search",
    "vace_get_info",
]

if _VACE_AVAILABLE:
    _logger.info("VACE adapter configured")
else:
    _logger.debug("VACE adapter not configured")
