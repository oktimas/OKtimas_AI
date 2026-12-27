"""Cacti/cacti integration for OKTIMAS.

Cacti/cacti (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Cacti/cacti

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CACTI_CACTI_URL',)
_CACTI_CACTI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CACTI_CACTI_ENDPOINT = _val
        break
_CACTI_CACTI_AVAILABLE = bool(_CACTI_CACTI_ENDPOINT)
_CACTI_CACTI_IMPORT_ERROR = None if _CACTI_CACTI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cacti/cacti adapter"
)


_logger = logging.getLogger("oktimas.cacti_cacti")


def is_cacti_cacti_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CACTI_CACTI_AVAILABLE


def cacti_cacti_memory_add(text: str, namespace: str = "cacti_cacti") -> str:
    """Store a note in the OKTIMAS memory layer under the Cacti/cacti namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cacti_cacti_memory_search(query: str, namespace: str = "cacti_cacti", k: int = 3) -> list:
    """Search OKTIMAS memory for Cacti/cacti notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cacti_cacti_get_info() -> dict:
    """Return Cacti/cacti integration info for discovery/registry."""
    return {
        "name": "Cacti/cacti",
        "repo": "https://github.com/Cacti/cacti",
        "license": "unverified",
        "kind": "adapter",
        "available": _CACTI_CACTI_AVAILABLE,
        "load_error": _CACTI_CACTI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cacti_cacti_available",
            "cacti_cacti_memory_add",
            "cacti_cacti_memory_search",
        ],
    }


__all__ = [
    "is_cacti_cacti_available",
    "cacti_cacti_memory_add",
    "cacti_cacti_memory_search",
    "cacti_cacti_get_info",
]

if _CACTI_CACTI_AVAILABLE:
    _logger.info("Cacti/cacti adapter configured")
else:
    _logger.debug("Cacti/cacti adapter not configured")
