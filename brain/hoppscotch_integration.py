"""Hoppscotch integration for OKTIMAS.

Hoppscotch (unverified) [539] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hoppscotch/hoppscotch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HOPPSCOTCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOPPSCOTCH_ENDPOINT = _val
        break
_HOPPSCOTCH_AVAILABLE = bool(_HOPPSCOTCH_ENDPOINT)
_HOPPSCOTCH_IMPORT_ERROR = None if _HOPPSCOTCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Hoppscotch adapter"
)


_logger = logging.getLogger("oktimas.hoppscotch")


def is_hoppscotch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOPPSCOTCH_AVAILABLE


def hoppscotch_memory_add(text: str, namespace: str = "hoppscotch") -> str:
    """Store a note in the OKTIMAS memory layer under the Hoppscotch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hoppscotch_memory_search(query: str, namespace: str = "hoppscotch", k: int = 3) -> list:
    """Search OKTIMAS memory for Hoppscotch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hoppscotch_get_info() -> dict:
    """Return Hoppscotch integration info for discovery/registry."""
    return {
        "name": "Hoppscotch",
        "repo": "https://github.com/hoppscotch/hoppscotch",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOPPSCOTCH_AVAILABLE,
        "load_error": _HOPPSCOTCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hoppscotch_available",
            "hoppscotch_memory_add",
            "hoppscotch_memory_search",
        ],
    }


__all__ = [
    "is_hoppscotch_available",
    "hoppscotch_memory_add",
    "hoppscotch_memory_search",
    "hoppscotch_get_info",
]

if _HOPPSCOTCH_AVAILABLE:
    _logger.info("Hoppscotch adapter configured")
else:
    _logger.debug("Hoppscotch adapter not configured")
