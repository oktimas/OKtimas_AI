"""darktable-org/darktable integration for OKTIMAS.

darktable-org/darktable (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/darktable-org/darktable

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DARKTABLE_ORG_DARKTABLE_URL',)
_DARKTABLE_ORG_DARKTABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DARKTABLE_ORG_DARKTABLE_ENDPOINT = _val
        break
_DARKTABLE_ORG_DARKTABLE_AVAILABLE = bool(_DARKTABLE_ORG_DARKTABLE_ENDPOINT)
_DARKTABLE_ORG_DARKTABLE_IMPORT_ERROR = None if _DARKTABLE_ORG_DARKTABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the darktable-org/darktable adapter"
)


_logger = logging.getLogger("oktimas.darktable_org_darktable")


def is_darktable_org_darktable_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DARKTABLE_ORG_DARKTABLE_AVAILABLE


def darktable_org_darktable_memory_add(text: str, namespace: str = "darktable_org_darktable") -> str:
    """Store a note in the OKTIMAS memory layer under the darktable-org/darktable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def darktable_org_darktable_memory_search(query: str, namespace: str = "darktable_org_darktable", k: int = 3) -> list:
    """Search OKTIMAS memory for darktable-org/darktable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def darktable_org_darktable_get_info() -> dict:
    """Return darktable-org/darktable integration info for discovery/registry."""
    return {
        "name": "darktable-org/darktable",
        "repo": "https://github.com/darktable-org/darktable",
        "license": "unverified",
        "kind": "adapter",
        "available": _DARKTABLE_ORG_DARKTABLE_AVAILABLE,
        "load_error": _DARKTABLE_ORG_DARKTABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_darktable_org_darktable_available",
            "darktable_org_darktable_memory_add",
            "darktable_org_darktable_memory_search",
        ],
    }


__all__ = [
    "is_darktable_org_darktable_available",
    "darktable_org_darktable_memory_add",
    "darktable_org_darktable_memory_search",
    "darktable_org_darktable_get_info",
]

if _DARKTABLE_ORG_DARKTABLE_AVAILABLE:
    _logger.info("darktable-org/darktable adapter configured")
else:
    _logger.debug("darktable-org/darktable adapter not configured")
