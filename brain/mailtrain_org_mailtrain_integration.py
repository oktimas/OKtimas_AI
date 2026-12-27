"""Mailtrain-org/mailtrain integration for OKTIMAS.

Mailtrain-org/mailtrain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mailtrain-org/mailtrain

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAILTRAIN_ORG_MAILTRAIN_URL',)
_MAILTRAIN_ORG_MAILTRAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAILTRAIN_ORG_MAILTRAIN_ENDPOINT = _val
        break
_MAILTRAIN_ORG_MAILTRAIN_AVAILABLE = bool(_MAILTRAIN_ORG_MAILTRAIN_ENDPOINT)
_MAILTRAIN_ORG_MAILTRAIN_IMPORT_ERROR = None if _MAILTRAIN_ORG_MAILTRAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mailtrain-org/mailtrain adapter"
)


_logger = logging.getLogger("oktimas.mailtrain_org_mailtrain")


def is_mailtrain_org_mailtrain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAILTRAIN_ORG_MAILTRAIN_AVAILABLE


def mailtrain_org_mailtrain_memory_add(text: str, namespace: str = "mailtrain_org_mailtrain") -> str:
    """Store a note in the OKTIMAS memory layer under the Mailtrain-org/mailtrain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mailtrain_org_mailtrain_memory_search(query: str, namespace: str = "mailtrain_org_mailtrain", k: int = 3) -> list:
    """Search OKTIMAS memory for Mailtrain-org/mailtrain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mailtrain_org_mailtrain_get_info() -> dict:
    """Return Mailtrain-org/mailtrain integration info for discovery/registry."""
    return {
        "name": "Mailtrain-org/mailtrain",
        "repo": "https://github.com/Mailtrain-org/mailtrain",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAILTRAIN_ORG_MAILTRAIN_AVAILABLE,
        "load_error": _MAILTRAIN_ORG_MAILTRAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mailtrain_org_mailtrain_available",
            "mailtrain_org_mailtrain_memory_add",
            "mailtrain_org_mailtrain_memory_search",
        ],
    }


__all__ = [
    "is_mailtrain_org_mailtrain_available",
    "mailtrain_org_mailtrain_memory_add",
    "mailtrain_org_mailtrain_memory_search",
    "mailtrain_org_mailtrain_get_info",
]

if _MAILTRAIN_ORG_MAILTRAIN_AVAILABLE:
    _logger.info("Mailtrain-org/mailtrain adapter configured")
else:
    _logger.debug("Mailtrain-org/mailtrain adapter not configured")
