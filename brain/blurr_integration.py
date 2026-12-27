"""blurr integration for OKTIMAS.

blurr (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Ayush0Chaudhary/blurr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLURR_URL',)
_BLURR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLURR_ENDPOINT = _val
        break
_BLURR_AVAILABLE = bool(_BLURR_ENDPOINT)
_BLURR_IMPORT_ERROR = None if _BLURR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the blurr adapter"
)


_logger = logging.getLogger("oktimas.blurr")


def is_blurr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLURR_AVAILABLE


def blurr_memory_add(text: str, namespace: str = "blurr") -> str:
    """Store a note in the OKTIMAS memory layer under the blurr namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blurr_memory_search(query: str, namespace: str = "blurr", k: int = 3) -> list:
    """Search OKTIMAS memory for blurr notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blurr_get_info() -> dict:
    """Return blurr integration info for discovery/registry."""
    return {
        "name": "blurr",
        "repo": "https://github.com/Ayush0Chaudhary/blurr",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLURR_AVAILABLE,
        "load_error": _BLURR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blurr_available",
            "blurr_memory_add",
            "blurr_memory_search",
        ],
    }


__all__ = [
    "is_blurr_available",
    "blurr_memory_add",
    "blurr_memory_search",
    "blurr_get_info",
]

if _BLURR_AVAILABLE:
    _logger.info("blurr adapter configured")
else:
    _logger.debug("blurr adapter not configured")
