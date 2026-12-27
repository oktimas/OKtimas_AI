"""eReuse/org integration for OKTIMAS.

eReuse/org (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eReuse/org

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EREUSE_ORG_URL',)
_EREUSE_ORG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EREUSE_ORG_ENDPOINT = _val
        break
_EREUSE_ORG_AVAILABLE = bool(_EREUSE_ORG_ENDPOINT)
_EREUSE_ORG_IMPORT_ERROR = None if _EREUSE_ORG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eReuse/org adapter"
)


_logger = logging.getLogger("oktimas.ereuse_org")


def is_ereuse_org_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EREUSE_ORG_AVAILABLE


def ereuse_org_memory_add(text: str, namespace: str = "ereuse_org") -> str:
    """Store a note in the OKTIMAS memory layer under the eReuse/org namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ereuse_org_memory_search(query: str, namespace: str = "ereuse_org", k: int = 3) -> list:
    """Search OKTIMAS memory for eReuse/org notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ereuse_org_get_info() -> dict:
    """Return eReuse/org integration info for discovery/registry."""
    return {
        "name": "eReuse/org",
        "repo": "https://github.com/eReuse/org",
        "license": "unverified",
        "kind": "adapter",
        "available": _EREUSE_ORG_AVAILABLE,
        "load_error": _EREUSE_ORG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ereuse_org_available",
            "ereuse_org_memory_add",
            "ereuse_org_memory_search",
        ],
    }


__all__ = [
    "is_ereuse_org_available",
    "ereuse_org_memory_add",
    "ereuse_org_memory_search",
    "ereuse_org_get_info",
]

if _EREUSE_ORG_AVAILABLE:
    _logger.info("eReuse/org adapter configured")
else:
    _logger.debug("eReuse/org adapter not configured")
