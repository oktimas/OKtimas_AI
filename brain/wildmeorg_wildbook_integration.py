"""WildMeOrg/Wildbook integration for OKTIMAS.

WildMeOrg/Wildbook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/WildMeOrg/Wildbook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WILDMEORG_WILDBOOK_URL',)
_WILDMEORG_WILDBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WILDMEORG_WILDBOOK_ENDPOINT = _val
        break
_WILDMEORG_WILDBOOK_AVAILABLE = bool(_WILDMEORG_WILDBOOK_ENDPOINT)
_WILDMEORG_WILDBOOK_IMPORT_ERROR = None if _WILDMEORG_WILDBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WildMeOrg/Wildbook adapter"
)


_logger = logging.getLogger("oktimas.wildmeorg_wildbook")


def is_wildmeorg_wildbook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WILDMEORG_WILDBOOK_AVAILABLE


def wildmeorg_wildbook_memory_add(text: str, namespace: str = "wildmeorg_wildbook") -> str:
    """Store a note in the OKTIMAS memory layer under the WildMeOrg/Wildbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wildmeorg_wildbook_memory_search(query: str, namespace: str = "wildmeorg_wildbook", k: int = 3) -> list:
    """Search OKTIMAS memory for WildMeOrg/Wildbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wildmeorg_wildbook_get_info() -> dict:
    """Return WildMeOrg/Wildbook integration info for discovery/registry."""
    return {
        "name": "WildMeOrg/Wildbook",
        "repo": "https://github.com/WildMeOrg/Wildbook",
        "license": "unverified",
        "kind": "adapter",
        "available": _WILDMEORG_WILDBOOK_AVAILABLE,
        "load_error": _WILDMEORG_WILDBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wildmeorg_wildbook_available",
            "wildmeorg_wildbook_memory_add",
            "wildmeorg_wildbook_memory_search",
        ],
    }


__all__ = [
    "is_wildmeorg_wildbook_available",
    "wildmeorg_wildbook_memory_add",
    "wildmeorg_wildbook_memory_search",
    "wildmeorg_wildbook_get_info",
]

if _WILDMEORG_WILDBOOK_AVAILABLE:
    _logger.info("WildMeOrg/Wildbook adapter configured")
else:
    _logger.debug("WildMeOrg/Wildbook adapter not configured")
