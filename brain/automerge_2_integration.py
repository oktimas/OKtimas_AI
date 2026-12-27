"""Automerge integration for OKTIMAS.

Automerge (unverified) [435] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/automerge/automerge

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOMERGE_2_URL',)
_AUTOMERGE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOMERGE_2_ENDPOINT = _val
        break
_AUTOMERGE_2_AVAILABLE = bool(_AUTOMERGE_2_ENDPOINT)
_AUTOMERGE_2_IMPORT_ERROR = None if _AUTOMERGE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Automerge adapter"
)


_logger = logging.getLogger("oktimas.automerge_2")


def is_automerge_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOMERGE_2_AVAILABLE


def automerge_2_memory_add(text: str, namespace: str = "automerge_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Automerge namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def automerge_2_memory_search(query: str, namespace: str = "automerge_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Automerge notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def automerge_2_get_info() -> dict:
    """Return Automerge integration info for discovery/registry."""
    return {
        "name": "Automerge",
        "repo": "https://github.com/automerge/automerge",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOMERGE_2_AVAILABLE,
        "load_error": _AUTOMERGE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_automerge_2_available",
            "automerge_2_memory_add",
            "automerge_2_memory_search",
        ],
    }


__all__ = [
    "is_automerge_2_available",
    "automerge_2_memory_add",
    "automerge_2_memory_search",
    "automerge_2_get_info",
]

if _AUTOMERGE_2_AVAILABLE:
    _logger.info("Automerge adapter configured")
else:
    _logger.debug("Automerge adapter not configured")
