"""CornellLabofOrnithology/auk integration for OKTIMAS.

CornellLabofOrnithology/auk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CornellLabofOrnithology/auk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORNELLLABOFORNITHOLOGY_AUK_URL',)
_CORNELLLABOFORNITHOLOGY_AUK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORNELLLABOFORNITHOLOGY_AUK_ENDPOINT = _val
        break
_CORNELLLABOFORNITHOLOGY_AUK_AVAILABLE = bool(_CORNELLLABOFORNITHOLOGY_AUK_ENDPOINT)
_CORNELLLABOFORNITHOLOGY_AUK_IMPORT_ERROR = None if _CORNELLLABOFORNITHOLOGY_AUK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CornellLabofOrnithology/auk adapter"
)


_logger = logging.getLogger("oktimas.cornelllabofornithology_auk")


def is_cornelllabofornithology_auk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORNELLLABOFORNITHOLOGY_AUK_AVAILABLE


def cornelllabofornithology_auk_memory_add(text: str, namespace: str = "cornelllabofornithology_auk") -> str:
    """Store a note in the OKTIMAS memory layer under the CornellLabofOrnithology/auk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cornelllabofornithology_auk_memory_search(query: str, namespace: str = "cornelllabofornithology_auk", k: int = 3) -> list:
    """Search OKTIMAS memory for CornellLabofOrnithology/auk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cornelllabofornithology_auk_get_info() -> dict:
    """Return CornellLabofOrnithology/auk integration info for discovery/registry."""
    return {
        "name": "CornellLabofOrnithology/auk",
        "repo": "https://github.com/CornellLabofOrnithology/auk",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORNELLLABOFORNITHOLOGY_AUK_AVAILABLE,
        "load_error": _CORNELLLABOFORNITHOLOGY_AUK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cornelllabofornithology_auk_available",
            "cornelllabofornithology_auk_memory_add",
            "cornelllabofornithology_auk_memory_search",
        ],
    }


__all__ = [
    "is_cornelllabofornithology_auk_available",
    "cornelllabofornithology_auk_memory_add",
    "cornelllabofornithology_auk_memory_search",
    "cornelllabofornithology_auk_get_info",
]

if _CORNELLLABOFORNITHOLOGY_AUK_AVAILABLE:
    _logger.info("CornellLabofOrnithology/auk adapter configured")
else:
    _logger.debug("CornellLabofOrnithology/auk adapter not configured")
