"""Zeek integration for OKTIMAS.

Zeek (unverified) [436] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zeek/zeek

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZEEK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEEK_ENDPOINT = _val
        break
_ZEEK_AVAILABLE = bool(_ZEEK_ENDPOINT)
_ZEEK_IMPORT_ERROR = None if _ZEEK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zeek adapter"
)


_logger = logging.getLogger("oktimas.zeek")


def is_zeek_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEEK_AVAILABLE


def zeek_memory_add(text: str, namespace: str = "zeek") -> str:
    """Store a note in the OKTIMAS memory layer under the Zeek namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zeek_memory_search(query: str, namespace: str = "zeek", k: int = 3) -> list:
    """Search OKTIMAS memory for Zeek notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zeek_get_info() -> dict:
    """Return Zeek integration info for discovery/registry."""
    return {
        "name": "Zeek",
        "repo": "https://github.com/zeek/zeek",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEEK_AVAILABLE,
        "load_error": _ZEEK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zeek_available",
            "zeek_memory_add",
            "zeek_memory_search",
        ],
    }


__all__ = [
    "is_zeek_available",
    "zeek_memory_add",
    "zeek_memory_search",
    "zeek_get_info",
]

if _ZEEK_AVAILABLE:
    _logger.info("Zeek adapter configured")
else:
    _logger.debug("Zeek adapter not configured")
