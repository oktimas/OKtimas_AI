"""Easel integration for OKTIMAS.

Easel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zju-real/easel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EASEL_URL',)
_EASEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EASEL_ENDPOINT = _val
        break
_EASEL_AVAILABLE = bool(_EASEL_ENDPOINT)
_EASEL_IMPORT_ERROR = None if _EASEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Easel adapter"
)


_logger = logging.getLogger("oktimas.easel")


def is_easel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EASEL_AVAILABLE


def easel_memory_add(text: str, namespace: str = "easel") -> str:
    """Store a note in the OKTIMAS memory layer under the Easel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def easel_memory_search(query: str, namespace: str = "easel", k: int = 3) -> list:
    """Search OKTIMAS memory for Easel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def easel_get_info() -> dict:
    """Return Easel integration info for discovery/registry."""
    return {
        "name": "Easel",
        "repo": "https://github.com/zju-real/easel",
        "license": "unverified",
        "kind": "adapter",
        "available": _EASEL_AVAILABLE,
        "load_error": _EASEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_easel_available",
            "easel_memory_add",
            "easel_memory_search",
        ],
    }


__all__ = [
    "is_easel_available",
    "easel_memory_add",
    "easel_memory_search",
    "easel_get_info",
]

if _EASEL_AVAILABLE:
    _logger.info("Easel adapter configured")
else:
    _logger.debug("Easel adapter not configured")
