"""CornellLabofOrnithology/ebird-api integration for OKTIMAS.

CornellLabofOrnithology/ebird-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CornellLabofOrnithology/ebird-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORNELLLABOFORNITHOLOGY_EBIRD_API_URL',)
_CORNELLLABOFORNITHOLOGY_EBIRD_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORNELLLABOFORNITHOLOGY_EBIRD_API_ENDPOINT = _val
        break
_CORNELLLABOFORNITHOLOGY_EBIRD_API_AVAILABLE = bool(_CORNELLLABOFORNITHOLOGY_EBIRD_API_ENDPOINT)
_CORNELLLABOFORNITHOLOGY_EBIRD_API_IMPORT_ERROR = None if _CORNELLLABOFORNITHOLOGY_EBIRD_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CornellLabofOrnithology/ebird-api adapter"
)


_logger = logging.getLogger("oktimas.cornelllabofornithology_ebird_api")


def is_cornelllabofornithology_ebird_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORNELLLABOFORNITHOLOGY_EBIRD_API_AVAILABLE


def cornelllabofornithology_ebird_api_memory_add(text: str, namespace: str = "cornelllabofornithology_ebird_api") -> str:
    """Store a note in the OKTIMAS memory layer under the CornellLabofOrnithology/ebird-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cornelllabofornithology_ebird_api_memory_search(query: str, namespace: str = "cornelllabofornithology_ebird_api", k: int = 3) -> list:
    """Search OKTIMAS memory for CornellLabofOrnithology/ebird-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cornelllabofornithology_ebird_api_get_info() -> dict:
    """Return CornellLabofOrnithology/ebird-api integration info for discovery/registry."""
    return {
        "name": "CornellLabofOrnithology/ebird-api",
        "repo": "https://github.com/CornellLabofOrnithology/ebird-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORNELLLABOFORNITHOLOGY_EBIRD_API_AVAILABLE,
        "load_error": _CORNELLLABOFORNITHOLOGY_EBIRD_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cornelllabofornithology_ebird_api_available",
            "cornelllabofornithology_ebird_api_memory_add",
            "cornelllabofornithology_ebird_api_memory_search",
        ],
    }


__all__ = [
    "is_cornelllabofornithology_ebird_api_available",
    "cornelllabofornithology_ebird_api_memory_add",
    "cornelllabofornithology_ebird_api_memory_search",
    "cornelllabofornithology_ebird_api_get_info",
]

if _CORNELLLABOFORNITHOLOGY_EBIRD_API_AVAILABLE:
    _logger.info("CornellLabofOrnithology/ebird-api adapter configured")
else:
    _logger.debug("CornellLabofOrnithology/ebird-api adapter not configured")
