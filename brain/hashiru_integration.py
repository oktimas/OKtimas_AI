"""HASHIRU integration for OKTIMAS.

HASHIRU (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hashiru-ai/hashiru

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HASHIRU_URL',)
_HASHIRU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HASHIRU_ENDPOINT = _val
        break
_HASHIRU_AVAILABLE = bool(_HASHIRU_ENDPOINT)
_HASHIRU_IMPORT_ERROR = None if _HASHIRU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HASHIRU adapter"
)


_logger = logging.getLogger("oktimas.hashiru")


def is_hashiru_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HASHIRU_AVAILABLE


def hashiru_memory_add(text: str, namespace: str = "hashiru") -> str:
    """Store a note in the OKTIMAS memory layer under the HASHIRU namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hashiru_memory_search(query: str, namespace: str = "hashiru", k: int = 3) -> list:
    """Search OKTIMAS memory for HASHIRU notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hashiru_get_info() -> dict:
    """Return HASHIRU integration info for discovery/registry."""
    return {
        "name": "HASHIRU",
        "repo": "https://github.com/hashiru-ai/hashiru",
        "license": "unverified",
        "kind": "adapter",
        "available": _HASHIRU_AVAILABLE,
        "load_error": _HASHIRU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hashiru_available",
            "hashiru_memory_add",
            "hashiru_memory_search",
        ],
    }


__all__ = [
    "is_hashiru_available",
    "hashiru_memory_add",
    "hashiru_memory_search",
    "hashiru_get_info",
]

if _HASHIRU_AVAILABLE:
    _logger.info("HASHIRU adapter configured")
else:
    _logger.debug("HASHIRU adapter not configured")
