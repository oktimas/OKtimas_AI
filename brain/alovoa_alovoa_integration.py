"""Alovoa/alovoa integration for OKTIMAS.

Alovoa/alovoa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Alovoa/alovoa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALOVOA_ALOVOA_URL',)
_ALOVOA_ALOVOA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALOVOA_ALOVOA_ENDPOINT = _val
        break
_ALOVOA_ALOVOA_AVAILABLE = bool(_ALOVOA_ALOVOA_ENDPOINT)
_ALOVOA_ALOVOA_IMPORT_ERROR = None if _ALOVOA_ALOVOA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Alovoa/alovoa adapter"
)


_logger = logging.getLogger("oktimas.alovoa_alovoa")


def is_alovoa_alovoa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALOVOA_ALOVOA_AVAILABLE


def alovoa_alovoa_memory_add(text: str, namespace: str = "alovoa_alovoa") -> str:
    """Store a note in the OKTIMAS memory layer under the Alovoa/alovoa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alovoa_alovoa_memory_search(query: str, namespace: str = "alovoa_alovoa", k: int = 3) -> list:
    """Search OKTIMAS memory for Alovoa/alovoa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alovoa_alovoa_get_info() -> dict:
    """Return Alovoa/alovoa integration info for discovery/registry."""
    return {
        "name": "Alovoa/alovoa",
        "repo": "https://github.com/Alovoa/alovoa",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALOVOA_ALOVOA_AVAILABLE,
        "load_error": _ALOVOA_ALOVOA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alovoa_alovoa_available",
            "alovoa_alovoa_memory_add",
            "alovoa_alovoa_memory_search",
        ],
    }


__all__ = [
    "is_alovoa_alovoa_available",
    "alovoa_alovoa_memory_add",
    "alovoa_alovoa_memory_search",
    "alovoa_alovoa_get_info",
]

if _ALOVOA_ALOVOA_AVAILABLE:
    _logger.info("Alovoa/alovoa adapter configured")
else:
    _logger.debug("Alovoa/alovoa adapter not configured")
