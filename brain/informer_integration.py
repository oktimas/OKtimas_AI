"""Informer integration for OKTIMAS.

Informer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zhouhaoyi/informer2020

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INFORMER_URL',)
_INFORMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INFORMER_ENDPOINT = _val
        break
_INFORMER_AVAILABLE = bool(_INFORMER_ENDPOINT)
_INFORMER_IMPORT_ERROR = None if _INFORMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Informer adapter"
)


_logger = logging.getLogger("oktimas.informer")


def is_informer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INFORMER_AVAILABLE


def informer_memory_add(text: str, namespace: str = "informer") -> str:
    """Store a note in the OKTIMAS memory layer under the Informer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def informer_memory_search(query: str, namespace: str = "informer", k: int = 3) -> list:
    """Search OKTIMAS memory for Informer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def informer_get_info() -> dict:
    """Return Informer integration info for discovery/registry."""
    return {
        "name": "Informer",
        "repo": "https://github.com/zhouhaoyi/informer2020",
        "license": "unverified",
        "kind": "adapter",
        "available": _INFORMER_AVAILABLE,
        "load_error": _INFORMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_informer_available",
            "informer_memory_add",
            "informer_memory_search",
        ],
    }


__all__ = [
    "is_informer_available",
    "informer_memory_add",
    "informer_memory_search",
    "informer_get_info",
]

if _INFORMER_AVAILABLE:
    _logger.info("Informer adapter configured")
else:
    _logger.debug("Informer adapter not configured")
