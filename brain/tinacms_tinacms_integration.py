"""tinacms/tinacms integration for OKTIMAS.

tinacms/tinacms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tinacms/tinacms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TINACMS_TINACMS_URL',)
_TINACMS_TINACMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TINACMS_TINACMS_ENDPOINT = _val
        break
_TINACMS_TINACMS_AVAILABLE = bool(_TINACMS_TINACMS_ENDPOINT)
_TINACMS_TINACMS_IMPORT_ERROR = None if _TINACMS_TINACMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tinacms/tinacms adapter"
)


_logger = logging.getLogger("oktimas.tinacms_tinacms")


def is_tinacms_tinacms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TINACMS_TINACMS_AVAILABLE


def tinacms_tinacms_memory_add(text: str, namespace: str = "tinacms_tinacms") -> str:
    """Store a note in the OKTIMAS memory layer under the tinacms/tinacms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tinacms_tinacms_memory_search(query: str, namespace: str = "tinacms_tinacms", k: int = 3) -> list:
    """Search OKTIMAS memory for tinacms/tinacms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tinacms_tinacms_get_info() -> dict:
    """Return tinacms/tinacms integration info for discovery/registry."""
    return {
        "name": "tinacms/tinacms",
        "repo": "https://github.com/tinacms/tinacms",
        "license": "unverified",
        "kind": "adapter",
        "available": _TINACMS_TINACMS_AVAILABLE,
        "load_error": _TINACMS_TINACMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tinacms_tinacms_available",
            "tinacms_tinacms_memory_add",
            "tinacms_tinacms_memory_search",
        ],
    }


__all__ = [
    "is_tinacms_tinacms_available",
    "tinacms_tinacms_memory_add",
    "tinacms_tinacms_memory_search",
    "tinacms_tinacms_get_info",
]

if _TINACMS_TINACMS_AVAILABLE:
    _logger.info("tinacms/tinacms adapter configured")
else:
    _logger.debug("tinacms/tinacms adapter not configured")
