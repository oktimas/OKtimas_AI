"""edit integration for OKTIMAS.

edit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/edit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EDIT_URL',)
_EDIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EDIT_ENDPOINT = _val
        break
_EDIT_AVAILABLE = bool(_EDIT_ENDPOINT)
_EDIT_IMPORT_ERROR = None if _EDIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the edit adapter"
)


_logger = logging.getLogger("oktimas.edit")


def is_edit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EDIT_AVAILABLE


def edit_memory_add(text: str, namespace: str = "edit") -> str:
    """Store a note in the OKTIMAS memory layer under the edit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def edit_memory_search(query: str, namespace: str = "edit", k: int = 3) -> list:
    """Search OKTIMAS memory for edit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def edit_get_info() -> dict:
    """Return edit integration info for discovery/registry."""
    return {
        "name": "edit",
        "repo": "https://github.com/microsoft/edit",
        "license": "unverified",
        "kind": "adapter",
        "available": _EDIT_AVAILABLE,
        "load_error": _EDIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_edit_available",
            "edit_memory_add",
            "edit_memory_search",
        ],
    }


__all__ = [
    "is_edit_available",
    "edit_memory_add",
    "edit_memory_search",
    "edit_get_info",
]

if _EDIT_AVAILABLE:
    _logger.info("edit adapter configured")
else:
    _logger.debug("edit adapter not configured")
