"""pleroma/pleroma integration for OKTIMAS.

pleroma/pleroma (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pleroma/pleroma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLEROMA_PLEROMA_URL',)
_PLEROMA_PLEROMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLEROMA_PLEROMA_ENDPOINT = _val
        break
_PLEROMA_PLEROMA_AVAILABLE = bool(_PLEROMA_PLEROMA_ENDPOINT)
_PLEROMA_PLEROMA_IMPORT_ERROR = None if _PLEROMA_PLEROMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pleroma/pleroma adapter"
)


_logger = logging.getLogger("oktimas.pleroma_pleroma")


def is_pleroma_pleroma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLEROMA_PLEROMA_AVAILABLE


def pleroma_pleroma_memory_add(text: str, namespace: str = "pleroma_pleroma") -> str:
    """Store a note in the OKTIMAS memory layer under the pleroma/pleroma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pleroma_pleroma_memory_search(query: str, namespace: str = "pleroma_pleroma", k: int = 3) -> list:
    """Search OKTIMAS memory for pleroma/pleroma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pleroma_pleroma_get_info() -> dict:
    """Return pleroma/pleroma integration info for discovery/registry."""
    return {
        "name": "pleroma/pleroma",
        "repo": "https://github.com/pleroma/pleroma",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLEROMA_PLEROMA_AVAILABLE,
        "load_error": _PLEROMA_PLEROMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pleroma_pleroma_available",
            "pleroma_pleroma_memory_add",
            "pleroma_pleroma_memory_search",
        ],
    }


__all__ = [
    "is_pleroma_pleroma_available",
    "pleroma_pleroma_memory_add",
    "pleroma_pleroma_memory_search",
    "pleroma_pleroma_get_info",
]

if _PLEROMA_PLEROMA_AVAILABLE:
    _logger.info("pleroma/pleroma adapter configured")
else:
    _logger.debug("pleroma/pleroma adapter not configured")
