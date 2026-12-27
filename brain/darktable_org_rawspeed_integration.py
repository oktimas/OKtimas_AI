"""darktable-org/rawspeed integration for OKTIMAS.

darktable-org/rawspeed (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/darktable-org/rawspeed

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DARKTABLE_ORG_RAWSPEED_URL',)
_DARKTABLE_ORG_RAWSPEED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DARKTABLE_ORG_RAWSPEED_ENDPOINT = _val
        break
_DARKTABLE_ORG_RAWSPEED_AVAILABLE = bool(_DARKTABLE_ORG_RAWSPEED_ENDPOINT)
_DARKTABLE_ORG_RAWSPEED_IMPORT_ERROR = None if _DARKTABLE_ORG_RAWSPEED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the darktable-org/rawspeed adapter"
)


_logger = logging.getLogger("oktimas.darktable_org_rawspeed")


def is_darktable_org_rawspeed_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DARKTABLE_ORG_RAWSPEED_AVAILABLE


def darktable_org_rawspeed_memory_add(text: str, namespace: str = "darktable_org_rawspeed") -> str:
    """Store a note in the OKTIMAS memory layer under the darktable-org/rawspeed namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def darktable_org_rawspeed_memory_search(query: str, namespace: str = "darktable_org_rawspeed", k: int = 3) -> list:
    """Search OKTIMAS memory for darktable-org/rawspeed notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def darktable_org_rawspeed_get_info() -> dict:
    """Return darktable-org/rawspeed integration info for discovery/registry."""
    return {
        "name": "darktable-org/rawspeed",
        "repo": "https://github.com/darktable-org/rawspeed",
        "license": "unverified",
        "kind": "adapter",
        "available": _DARKTABLE_ORG_RAWSPEED_AVAILABLE,
        "load_error": _DARKTABLE_ORG_RAWSPEED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_darktable_org_rawspeed_available",
            "darktable_org_rawspeed_memory_add",
            "darktable_org_rawspeed_memory_search",
        ],
    }


__all__ = [
    "is_darktable_org_rawspeed_available",
    "darktable_org_rawspeed_memory_add",
    "darktable_org_rawspeed_memory_search",
    "darktable_org_rawspeed_get_info",
]

if _DARKTABLE_ORG_RAWSPEED_AVAILABLE:
    _logger.info("darktable-org/rawspeed adapter configured")
else:
    _logger.debug("darktable-org/rawspeed adapter not configured")
