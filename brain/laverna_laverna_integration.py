"""Laverna/laverna integration for OKTIMAS.

Laverna/laverna (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Laverna/laverna

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LAVERNA_LAVERNA_URL',)
_LAVERNA_LAVERNA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAVERNA_LAVERNA_ENDPOINT = _val
        break
_LAVERNA_LAVERNA_AVAILABLE = bool(_LAVERNA_LAVERNA_ENDPOINT)
_LAVERNA_LAVERNA_IMPORT_ERROR = None if _LAVERNA_LAVERNA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Laverna/laverna adapter"
)


_logger = logging.getLogger("oktimas.laverna_laverna")


def is_laverna_laverna_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAVERNA_LAVERNA_AVAILABLE


def laverna_laverna_memory_add(text: str, namespace: str = "laverna_laverna") -> str:
    """Store a note in the OKTIMAS memory layer under the Laverna/laverna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def laverna_laverna_memory_search(query: str, namespace: str = "laverna_laverna", k: int = 3) -> list:
    """Search OKTIMAS memory for Laverna/laverna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def laverna_laverna_get_info() -> dict:
    """Return Laverna/laverna integration info for discovery/registry."""
    return {
        "name": "Laverna/laverna",
        "repo": "https://github.com/Laverna/laverna",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAVERNA_LAVERNA_AVAILABLE,
        "load_error": _LAVERNA_LAVERNA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_laverna_laverna_available",
            "laverna_laverna_memory_add",
            "laverna_laverna_memory_search",
        ],
    }


__all__ = [
    "is_laverna_laverna_available",
    "laverna_laverna_memory_add",
    "laverna_laverna_memory_search",
    "laverna_laverna_get_info",
]

if _LAVERNA_LAVERNA_AVAILABLE:
    _logger.info("Laverna/laverna adapter configured")
else:
    _logger.debug("Laverna/laverna adapter not configured")
