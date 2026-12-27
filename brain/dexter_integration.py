"""dexter integration for OKTIMAS.

dexter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/virattt/dexter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEXTER_URL',)
_DEXTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEXTER_ENDPOINT = _val
        break
_DEXTER_AVAILABLE = bool(_DEXTER_ENDPOINT)
_DEXTER_IMPORT_ERROR = None if _DEXTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dexter adapter"
)


_logger = logging.getLogger("oktimas.dexter")


def is_dexter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEXTER_AVAILABLE


def dexter_memory_add(text: str, namespace: str = "dexter") -> str:
    """Store a note in the OKTIMAS memory layer under the dexter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dexter_memory_search(query: str, namespace: str = "dexter", k: int = 3) -> list:
    """Search OKTIMAS memory for dexter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dexter_get_info() -> dict:
    """Return dexter integration info for discovery/registry."""
    return {
        "name": "dexter",
        "repo": "https://github.com/virattt/dexter",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEXTER_AVAILABLE,
        "load_error": _DEXTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dexter_available",
            "dexter_memory_add",
            "dexter_memory_search",
        ],
    }


__all__ = [
    "is_dexter_available",
    "dexter_memory_add",
    "dexter_memory_search",
    "dexter_get_info",
]

if _DEXTER_AVAILABLE:
    _logger.info("dexter adapter configured")
else:
    _logger.debug("dexter adapter not configured")
