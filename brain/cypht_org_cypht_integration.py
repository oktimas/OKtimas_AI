"""cypht-org/cypht integration for OKTIMAS.

cypht-org/cypht (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cypht-org/cypht

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CYPHT_ORG_CYPHT_URL',)
_CYPHT_ORG_CYPHT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CYPHT_ORG_CYPHT_ENDPOINT = _val
        break
_CYPHT_ORG_CYPHT_AVAILABLE = bool(_CYPHT_ORG_CYPHT_ENDPOINT)
_CYPHT_ORG_CYPHT_IMPORT_ERROR = None if _CYPHT_ORG_CYPHT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cypht-org/cypht adapter"
)


_logger = logging.getLogger("oktimas.cypht_org_cypht")


def is_cypht_org_cypht_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CYPHT_ORG_CYPHT_AVAILABLE


def cypht_org_cypht_memory_add(text: str, namespace: str = "cypht_org_cypht") -> str:
    """Store a note in the OKTIMAS memory layer under the cypht-org/cypht namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cypht_org_cypht_memory_search(query: str, namespace: str = "cypht_org_cypht", k: int = 3) -> list:
    """Search OKTIMAS memory for cypht-org/cypht notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cypht_org_cypht_get_info() -> dict:
    """Return cypht-org/cypht integration info for discovery/registry."""
    return {
        "name": "cypht-org/cypht",
        "repo": "https://github.com/cypht-org/cypht",
        "license": "unverified",
        "kind": "adapter",
        "available": _CYPHT_ORG_CYPHT_AVAILABLE,
        "load_error": _CYPHT_ORG_CYPHT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cypht_org_cypht_available",
            "cypht_org_cypht_memory_add",
            "cypht_org_cypht_memory_search",
        ],
    }


__all__ = [
    "is_cypht_org_cypht_available",
    "cypht_org_cypht_memory_add",
    "cypht_org_cypht_memory_search",
    "cypht_org_cypht_get_info",
]

if _CYPHT_ORG_CYPHT_AVAILABLE:
    _logger.info("cypht-org/cypht adapter configured")
else:
    _logger.debug("cypht-org/cypht adapter not configured")
