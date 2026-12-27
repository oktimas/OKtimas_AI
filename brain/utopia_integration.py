"""Utopia integration for OKTIMAS.

Utopia (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deeplethe/utopia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UTOPIA_URL',)
_UTOPIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UTOPIA_ENDPOINT = _val
        break
_UTOPIA_AVAILABLE = bool(_UTOPIA_ENDPOINT)
_UTOPIA_IMPORT_ERROR = None if _UTOPIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Utopia adapter"
)


_logger = logging.getLogger("oktimas.utopia")


def is_utopia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UTOPIA_AVAILABLE


def utopia_memory_add(text: str, namespace: str = "utopia") -> str:
    """Store a note in the OKTIMAS memory layer under the Utopia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def utopia_memory_search(query: str, namespace: str = "utopia", k: int = 3) -> list:
    """Search OKTIMAS memory for Utopia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def utopia_get_info() -> dict:
    """Return Utopia integration info for discovery/registry."""
    return {
        "name": "Utopia",
        "repo": "https://github.com/deeplethe/utopia",
        "license": "unverified",
        "kind": "adapter",
        "available": _UTOPIA_AVAILABLE,
        "load_error": _UTOPIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_utopia_available",
            "utopia_memory_add",
            "utopia_memory_search",
        ],
    }


__all__ = [
    "is_utopia_available",
    "utopia_memory_add",
    "utopia_memory_search",
    "utopia_get_info",
]

if _UTOPIA_AVAILABLE:
    _logger.info("Utopia adapter configured")
else:
    _logger.debug("Utopia adapter not configured")
