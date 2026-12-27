"""Nuxt integration for OKTIMAS.

Nuxt (unverified) [496] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nuxt/nuxt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NUXT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUXT_ENDPOINT = _val
        break
_NUXT_AVAILABLE = bool(_NUXT_ENDPOINT)
_NUXT_IMPORT_ERROR = None if _NUXT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nuxt adapter"
)


_logger = logging.getLogger("oktimas.nuxt")


def is_nuxt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUXT_AVAILABLE


def nuxt_memory_add(text: str, namespace: str = "nuxt") -> str:
    """Store a note in the OKTIMAS memory layer under the Nuxt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuxt_memory_search(query: str, namespace: str = "nuxt", k: int = 3) -> list:
    """Search OKTIMAS memory for Nuxt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuxt_get_info() -> dict:
    """Return Nuxt integration info for discovery/registry."""
    return {
        "name": "Nuxt",
        "repo": "https://github.com/nuxt/nuxt",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUXT_AVAILABLE,
        "load_error": _NUXT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuxt_available",
            "nuxt_memory_add",
            "nuxt_memory_search",
        ],
    }


__all__ = [
    "is_nuxt_available",
    "nuxt_memory_add",
    "nuxt_memory_search",
    "nuxt_get_info",
]

if _NUXT_AVAILABLE:
    _logger.info("Nuxt adapter configured")
else:
    _logger.debug("Nuxt adapter not configured")
