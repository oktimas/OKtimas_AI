"""Kuato integration for OKTIMAS.

Kuato (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alexknowshtml/kuato

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KUATO_URL',)
_KUATO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KUATO_ENDPOINT = _val
        break
_KUATO_AVAILABLE = bool(_KUATO_ENDPOINT)
_KUATO_IMPORT_ERROR = None if _KUATO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kuato adapter"
)


_logger = logging.getLogger("oktimas.kuato")


def is_kuato_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KUATO_AVAILABLE


def kuato_memory_add(text: str, namespace: str = "kuato") -> str:
    """Store a note in the OKTIMAS memory layer under the Kuato namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kuato_memory_search(query: str, namespace: str = "kuato", k: int = 3) -> list:
    """Search OKTIMAS memory for Kuato notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kuato_get_info() -> dict:
    """Return Kuato integration info for discovery/registry."""
    return {
        "name": "Kuato",
        "repo": "https://github.com/alexknowshtml/kuato",
        "license": "unverified",
        "kind": "adapter",
        "available": _KUATO_AVAILABLE,
        "load_error": _KUATO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kuato_available",
            "kuato_memory_add",
            "kuato_memory_search",
        ],
    }


__all__ = [
    "is_kuato_available",
    "kuato_memory_add",
    "kuato_memory_search",
    "kuato_get_info",
]

if _KUATO_AVAILABLE:
    _logger.info("Kuato adapter configured")
else:
    _logger.debug("Kuato adapter not configured")
