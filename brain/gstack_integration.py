"""gstack integration for OKTIMAS.

gstack (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/garrytan/gstack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GSTACK_URL',)
_GSTACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GSTACK_ENDPOINT = _val
        break
_GSTACK_AVAILABLE = bool(_GSTACK_ENDPOINT)
_GSTACK_IMPORT_ERROR = None if _GSTACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gstack adapter"
)


_logger = logging.getLogger("oktimas.gstack")


def is_gstack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GSTACK_AVAILABLE


def gstack_memory_add(text: str, namespace: str = "gstack") -> str:
    """Store a note in the OKTIMAS memory layer under the gstack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gstack_memory_search(query: str, namespace: str = "gstack", k: int = 3) -> list:
    """Search OKTIMAS memory for gstack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gstack_get_info() -> dict:
    """Return gstack integration info for discovery/registry."""
    return {
        "name": "gstack",
        "repo": "https://github.com/garrytan/gstack",
        "license": "unverified",
        "kind": "adapter",
        "available": _GSTACK_AVAILABLE,
        "load_error": _GSTACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gstack_available",
            "gstack_memory_add",
            "gstack_memory_search",
        ],
    }


__all__ = [
    "is_gstack_available",
    "gstack_memory_add",
    "gstack_memory_search",
    "gstack_get_info",
]

if _GSTACK_AVAILABLE:
    _logger.info("gstack adapter configured")
else:
    _logger.debug("gstack adapter not configured")
