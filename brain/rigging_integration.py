"""Rigging integration for OKTIMAS.

Rigging (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dreadnode/rigging

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RIGGING_URL',)
_RIGGING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RIGGING_ENDPOINT = _val
        break
_RIGGING_AVAILABLE = bool(_RIGGING_ENDPOINT)
_RIGGING_IMPORT_ERROR = None if _RIGGING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Rigging adapter"
)


_logger = logging.getLogger("oktimas.rigging")


def is_rigging_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RIGGING_AVAILABLE


def rigging_memory_add(text: str, namespace: str = "rigging") -> str:
    """Store a note in the OKTIMAS memory layer under the Rigging namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rigging_memory_search(query: str, namespace: str = "rigging", k: int = 3) -> list:
    """Search OKTIMAS memory for Rigging notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rigging_get_info() -> dict:
    """Return Rigging integration info for discovery/registry."""
    return {
        "name": "Rigging",
        "repo": "https://github.com/dreadnode/rigging",
        "license": "unverified",
        "kind": "adapter",
        "available": _RIGGING_AVAILABLE,
        "load_error": _RIGGING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rigging_available",
            "rigging_memory_add",
            "rigging_memory_search",
        ],
    }


__all__ = [
    "is_rigging_available",
    "rigging_memory_add",
    "rigging_memory_search",
    "rigging_get_info",
]

if _RIGGING_AVAILABLE:
    _logger.info("Rigging adapter configured")
else:
    _logger.debug("Rigging adapter not configured")
