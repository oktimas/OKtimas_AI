"""Automatisch integration for OKTIMAS.

Automatisch (unverified) [564] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/automatisch/automatisch

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AUTOMATISCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMATISCH_ENDPOINT = _val
        break
_AUTOMATISCH_AVAILABLE = bool(_AUTOMATISCH_ENDPOINT)
_AUTOMATISCH_IMPORT_ERROR = None if _AUTOMATISCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Automatisch adapter"
)


_logger = logging.getLogger("oktimas.automatisch")


def is_automatisch_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMATISCH_AVAILABLE


def automatisch_memory_add(text: str, namespace: str = "automatisch") -> str:
    """Store a note in the OKTIMAS memory layer under the Automatisch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automatisch_memory_search(query: str, namespace: str = "automatisch", k: int = 3) -> list:
    """Search OKTIMAS memory for Automatisch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automatisch_get_info() -> dict:
    """Return Automatisch integration info for discovery/registry."""
    return {
        "name": "Automatisch",
        "repo": "https://github.com/automatisch/automatisch",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOMATISCH_AVAILABLE,
        "load_error": _AUTOMATISCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automatisch_available",
            "automatisch_memory_add",
            "automatisch_memory_search",
        ],
    }


__all__ = [
    "is_automatisch_available",
    "automatisch_memory_add",
    "automatisch_memory_search",
    "automatisch_get_info",
]

if _AUTOMATISCH_AVAILABLE:
    _logger.info("Automatisch adapter configured")
else:
    _logger.debug("Automatisch adapter not configured")
