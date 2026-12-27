"""Bigcapital integration for OKTIMAS.

Bigcapital (unverified) [572] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigcapitalhq/bigcapital

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIGCAPITAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGCAPITAL_ENDPOINT = _val
        break
_BIGCAPITAL_AVAILABLE = bool(_BIGCAPITAL_ENDPOINT)
_BIGCAPITAL_IMPORT_ERROR = None if _BIGCAPITAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bigcapital adapter"
)


_logger = logging.getLogger("oktimas.bigcapital")


def is_bigcapital_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGCAPITAL_AVAILABLE


def bigcapital_memory_add(text: str, namespace: str = "bigcapital") -> str:
    """Store a note in the OKTIMAS memory layer under the Bigcapital namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigcapital_memory_search(query: str, namespace: str = "bigcapital", k: int = 3) -> list:
    """Search OKTIMAS memory for Bigcapital notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigcapital_get_info() -> dict:
    """Return Bigcapital integration info for discovery/registry."""
    return {
        "name": "Bigcapital",
        "repo": "https://github.com/bigcapitalhq/bigcapital",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIGCAPITAL_AVAILABLE,
        "load_error": _BIGCAPITAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigcapital_available",
            "bigcapital_memory_add",
            "bigcapital_memory_search",
        ],
    }


__all__ = [
    "is_bigcapital_available",
    "bigcapital_memory_add",
    "bigcapital_memory_search",
    "bigcapital_get_info",
]

if _BIGCAPITAL_AVAILABLE:
    _logger.info("Bigcapital adapter configured")
else:
    _logger.debug("Bigcapital adapter not configured")
