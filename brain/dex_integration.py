"""Dex integration for OKTIMAS.

Dex (unverified) [264] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dexidp/dex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEX_URL',)
_DEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEX_ENDPOINT = _val
        break
_DEX_AVAILABLE = bool(_DEX_ENDPOINT)
_DEX_IMPORT_ERROR = None if _DEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dex adapter"
)


_logger = logging.getLogger("oktimas.dex")


def is_dex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEX_AVAILABLE


def dex_memory_add(text: str, namespace: str = "dex") -> str:
    """Store a note in the OKTIMAS memory layer under the Dex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dex_memory_search(query: str, namespace: str = "dex", k: int = 3) -> list:
    """Search OKTIMAS memory for Dex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dex_get_info() -> dict:
    """Return Dex integration info for discovery/registry."""
    return {
        "name": "Dex",
        "repo": "https://github.com/dexidp/dex",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEX_AVAILABLE,
        "load_error": _DEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dex_available",
            "dex_memory_add",
            "dex_memory_search",
        ],
    }


__all__ = [
    "is_dex_available",
    "dex_memory_add",
    "dex_memory_search",
    "dex_get_info",
]

if _DEX_AVAILABLE:
    _logger.info("Dex adapter configured")
else:
    _logger.debug("Dex adapter not configured")
