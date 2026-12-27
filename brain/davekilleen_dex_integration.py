"""Dex integration for OKTIMAS.

Dex (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/davekilleen/dex

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAVEKILLEEN_DEX_URL',)
_DAVEKILLEEN_DEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAVEKILLEEN_DEX_ENDPOINT = _val
        break
_DAVEKILLEEN_DEX_AVAILABLE = bool(_DAVEKILLEEN_DEX_ENDPOINT)
_DAVEKILLEEN_DEX_IMPORT_ERROR = None if _DAVEKILLEEN_DEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Dex adapter"
)


_logger = logging.getLogger("oktimas.davekilleen_dex")


def is_davekilleen_dex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAVEKILLEEN_DEX_AVAILABLE


def davekilleen_dex_memory_add(text: str, namespace: str = "davekilleen_dex") -> str:
    """Store a note in the OKTIMAS memory layer under the Dex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def davekilleen_dex_memory_search(query: str, namespace: str = "davekilleen_dex", k: int = 3) -> list:
    """Search OKTIMAS memory for Dex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def davekilleen_dex_get_info() -> dict:
    """Return Dex integration info for discovery/registry."""
    return {
        "name": "Dex",
        "repo": "https://github.com/davekilleen/dex",
        "license": "MIT",
        "kind": "adapter",
        "available": _DAVEKILLEEN_DEX_AVAILABLE,
        "load_error": _DAVEKILLEEN_DEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_davekilleen_dex_available",
            "davekilleen_dex_memory_add",
            "davekilleen_dex_memory_search",
        ],
    }


__all__ = [
    "is_davekilleen_dex_available",
    "davekilleen_dex_memory_add",
    "davekilleen_dex_memory_search",
    "davekilleen_dex_get_info",
]

if _DAVEKILLEEN_DEX_AVAILABLE:
    _logger.info("Dex adapter configured")
else:
    _logger.debug("Dex adapter not configured")
