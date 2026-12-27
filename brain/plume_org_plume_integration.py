"""Plume-org/Plume integration for OKTIMAS.

Plume-org/Plume (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Plume-org/Plume

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLUME_ORG_PLUME_URL',)
_PLUME_ORG_PLUME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLUME_ORG_PLUME_ENDPOINT = _val
        break
_PLUME_ORG_PLUME_AVAILABLE = bool(_PLUME_ORG_PLUME_ENDPOINT)
_PLUME_ORG_PLUME_IMPORT_ERROR = None if _PLUME_ORG_PLUME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Plume-org/Plume adapter"
)


_logger = logging.getLogger("oktimas.plume_org_plume")


def is_plume_org_plume_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLUME_ORG_PLUME_AVAILABLE


def plume_org_plume_memory_add(text: str, namespace: str = "plume_org_plume") -> str:
    """Store a note in the OKTIMAS memory layer under the Plume-org/Plume namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plume_org_plume_memory_search(query: str, namespace: str = "plume_org_plume", k: int = 3) -> list:
    """Search OKTIMAS memory for Plume-org/Plume notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plume_org_plume_get_info() -> dict:
    """Return Plume-org/Plume integration info for discovery/registry."""
    return {
        "name": "Plume-org/Plume",
        "repo": "https://github.com/Plume-org/Plume",
        "license": "unverified",
        "kind": "adapter",
        "available": _PLUME_ORG_PLUME_AVAILABLE,
        "load_error": _PLUME_ORG_PLUME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plume_org_plume_available",
            "plume_org_plume_memory_add",
            "plume_org_plume_memory_search",
        ],
    }


__all__ = [
    "is_plume_org_plume_available",
    "plume_org_plume_memory_add",
    "plume_org_plume_memory_search",
    "plume_org_plume_get_info",
]

if _PLUME_ORG_PLUME_AVAILABLE:
    _logger.info("Plume-org/Plume adapter configured")
else:
    _logger.debug("Plume-org/Plume adapter not configured")
