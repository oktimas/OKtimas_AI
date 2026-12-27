"""Grocy integration for OKTIMAS.

Grocy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grocy/grocy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROCY_URL',)
_GROCY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROCY_ENDPOINT = _val
        break
_GROCY_AVAILABLE = bool(_GROCY_ENDPOINT)
_GROCY_IMPORT_ERROR = None if _GROCY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Grocy adapter"
)


_logger = logging.getLogger("oktimas.grocy")


def is_grocy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROCY_AVAILABLE


def grocy_memory_add(text: str, namespace: str = "grocy") -> str:
    """Store a note in the OKTIMAS memory layer under the Grocy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grocy_memory_search(query: str, namespace: str = "grocy", k: int = 3) -> list:
    """Search OKTIMAS memory for Grocy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grocy_get_info() -> dict:
    """Return Grocy integration info for discovery/registry."""
    return {
        "name": "Grocy",
        "repo": "https://github.com/grocy/grocy",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROCY_AVAILABLE,
        "load_error": _GROCY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grocy_available",
            "grocy_memory_add",
            "grocy_memory_search",
        ],
    }


__all__ = [
    "is_grocy_available",
    "grocy_memory_add",
    "grocy_memory_search",
    "grocy_get_info",
]

if _GROCY_AVAILABLE:
    _logger.info("Grocy adapter configured")
else:
    _logger.debug("Grocy adapter not configured")
