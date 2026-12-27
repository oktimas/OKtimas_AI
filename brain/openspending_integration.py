"""OpenSpending integration for OKTIMAS.

OpenSpending (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openspending/openspending

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSPENDING_URL',)
_OPENSPENDING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSPENDING_ENDPOINT = _val
        break
_OPENSPENDING_AVAILABLE = bool(_OPENSPENDING_ENDPOINT)
_OPENSPENDING_IMPORT_ERROR = None if _OPENSPENDING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSpending adapter"
)


_logger = logging.getLogger("oktimas.openspending")


def is_openspending_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSPENDING_AVAILABLE


def openspending_memory_add(text: str, namespace: str = "openspending") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSpending namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openspending_memory_search(query: str, namespace: str = "openspending", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSpending notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openspending_get_info() -> dict:
    """Return OpenSpending integration info for discovery/registry."""
    return {
        "name": "OpenSpending",
        "repo": "https://github.com/openspending/openspending",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSPENDING_AVAILABLE,
        "load_error": _OPENSPENDING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openspending_available",
            "openspending_memory_add",
            "openspending_memory_search",
        ],
    }


__all__ = [
    "is_openspending_available",
    "openspending_memory_add",
    "openspending_memory_search",
    "openspending_get_info",
]

if _OPENSPENDING_AVAILABLE:
    _logger.info("OpenSpending adapter configured")
else:
    _logger.debug("OpenSpending adapter not configured")
