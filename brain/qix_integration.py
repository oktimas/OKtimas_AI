"""Qix integration for OKTIMAS.

Qix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ty4z2008/Qix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QIX_URL',)
_QIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QIX_ENDPOINT = _val
        break
_QIX_AVAILABLE = bool(_QIX_ENDPOINT)
_QIX_IMPORT_ERROR = None if _QIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qix adapter"
)


_logger = logging.getLogger("oktimas.qix")


def is_qix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QIX_AVAILABLE


def qix_memory_add(text: str, namespace: str = "qix") -> str:
    """Store a note in the OKTIMAS memory layer under the Qix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qix_memory_search(query: str, namespace: str = "qix", k: int = 3) -> list:
    """Search OKTIMAS memory for Qix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qix_get_info() -> dict:
    """Return Qix integration info for discovery/registry."""
    return {
        "name": "Qix",
        "repo": "https://github.com/ty4z2008/Qix",
        "license": "unverified",
        "kind": "adapter",
        "available": _QIX_AVAILABLE,
        "load_error": _QIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qix_available",
            "qix_memory_add",
            "qix_memory_search",
        ],
    }


__all__ = [
    "is_qix_available",
    "qix_memory_add",
    "qix_memory_search",
    "qix_get_info",
]

if _QIX_AVAILABLE:
    _logger.info("Qix adapter configured")
else:
    _logger.debug("Qix adapter not configured")
