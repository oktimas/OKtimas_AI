"""CornellLabofOrnithology/ebirdst integration for OKTIMAS.

CornellLabofOrnithology/ebirdst (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CornellLabofOrnithology/ebirdst

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CORNELLLABOFORNITHOLOGY_EBIRDST_URL',)
_CORNELLLABOFORNITHOLOGY_EBIRDST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CORNELLLABOFORNITHOLOGY_EBIRDST_ENDPOINT = _val
        break
_CORNELLLABOFORNITHOLOGY_EBIRDST_AVAILABLE = bool(_CORNELLLABOFORNITHOLOGY_EBIRDST_ENDPOINT)
_CORNELLLABOFORNITHOLOGY_EBIRDST_IMPORT_ERROR = None if _CORNELLLABOFORNITHOLOGY_EBIRDST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CornellLabofOrnithology/ebirdst adapter"
)


_logger = logging.getLogger("oktimas.cornelllabofornithology_ebirdst")


def is_cornelllabofornithology_ebirdst_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CORNELLLABOFORNITHOLOGY_EBIRDST_AVAILABLE


def cornelllabofornithology_ebirdst_memory_add(text: str, namespace: str = "cornelllabofornithology_ebirdst") -> str:
    """Store a note in the OKTIMAS memory layer under the CornellLabofOrnithology/ebirdst namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cornelllabofornithology_ebirdst_memory_search(query: str, namespace: str = "cornelllabofornithology_ebirdst", k: int = 3) -> list:
    """Search OKTIMAS memory for CornellLabofOrnithology/ebirdst notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cornelllabofornithology_ebirdst_get_info() -> dict:
    """Return CornellLabofOrnithology/ebirdst integration info for discovery/registry."""
    return {
        "name": "CornellLabofOrnithology/ebirdst",
        "repo": "https://github.com/CornellLabofOrnithology/ebirdst",
        "license": "unverified",
        "kind": "adapter",
        "available": _CORNELLLABOFORNITHOLOGY_EBIRDST_AVAILABLE,
        "load_error": _CORNELLLABOFORNITHOLOGY_EBIRDST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cornelllabofornithology_ebirdst_available",
            "cornelllabofornithology_ebirdst_memory_add",
            "cornelllabofornithology_ebirdst_memory_search",
        ],
    }


__all__ = [
    "is_cornelllabofornithology_ebirdst_available",
    "cornelllabofornithology_ebirdst_memory_add",
    "cornelllabofornithology_ebirdst_memory_search",
    "cornelllabofornithology_ebirdst_get_info",
]

if _CORNELLLABOFORNITHOLOGY_EBIRDST_AVAILABLE:
    _logger.info("CornellLabofOrnithology/ebirdst adapter configured")
else:
    _logger.debug("CornellLabofOrnithology/ebirdst adapter not configured")
