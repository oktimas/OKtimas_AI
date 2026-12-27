"""TrashOutNGO/TrashOut integration for OKTIMAS.

TrashOutNGO/TrashOut (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TrashOutNGO/TrashOut

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRASHOUTNGO_TRASHOUT_URL',)
_TRASHOUTNGO_TRASHOUT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRASHOUTNGO_TRASHOUT_ENDPOINT = _val
        break
_TRASHOUTNGO_TRASHOUT_AVAILABLE = bool(_TRASHOUTNGO_TRASHOUT_ENDPOINT)
_TRASHOUTNGO_TRASHOUT_IMPORT_ERROR = None if _TRASHOUTNGO_TRASHOUT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TrashOutNGO/TrashOut adapter"
)


_logger = logging.getLogger("oktimas.trashoutngo_trashout")


def is_trashoutngo_trashout_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRASHOUTNGO_TRASHOUT_AVAILABLE


def trashoutngo_trashout_memory_add(text: str, namespace: str = "trashoutngo_trashout") -> str:
    """Store a note in the OKTIMAS memory layer under the TrashOutNGO/TrashOut namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trashoutngo_trashout_memory_search(query: str, namespace: str = "trashoutngo_trashout", k: int = 3) -> list:
    """Search OKTIMAS memory for TrashOutNGO/TrashOut notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trashoutngo_trashout_get_info() -> dict:
    """Return TrashOutNGO/TrashOut integration info for discovery/registry."""
    return {
        "name": "TrashOutNGO/TrashOut",
        "repo": "https://github.com/TrashOutNGO/TrashOut",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRASHOUTNGO_TRASHOUT_AVAILABLE,
        "load_error": _TRASHOUTNGO_TRASHOUT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trashoutngo_trashout_available",
            "trashoutngo_trashout_memory_add",
            "trashoutngo_trashout_memory_search",
        ],
    }


__all__ = [
    "is_trashoutngo_trashout_available",
    "trashoutngo_trashout_memory_add",
    "trashoutngo_trashout_memory_search",
    "trashoutngo_trashout_get_info",
]

if _TRASHOUTNGO_TRASHOUT_AVAILABLE:
    _logger.info("TrashOutNGO/TrashOut adapter configured")
else:
    _logger.debug("TrashOutNGO/TrashOut adapter not configured")
