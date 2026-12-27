"""fujiapple852/trippy integration for OKTIMAS.

fujiapple852/trippy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fujiapple852/trippy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FUJIAPPLE852_TRIPPY_URL',)
_FUJIAPPLE852_TRIPPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FUJIAPPLE852_TRIPPY_ENDPOINT = _val
        break
_FUJIAPPLE852_TRIPPY_AVAILABLE = bool(_FUJIAPPLE852_TRIPPY_ENDPOINT)
_FUJIAPPLE852_TRIPPY_IMPORT_ERROR = None if _FUJIAPPLE852_TRIPPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fujiapple852/trippy adapter"
)


_logger = logging.getLogger("oktimas.fujiapple852_trippy")


def is_fujiapple852_trippy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FUJIAPPLE852_TRIPPY_AVAILABLE


def fujiapple852_trippy_memory_add(text: str, namespace: str = "fujiapple852_trippy") -> str:
    """Store a note in the OKTIMAS memory layer under the fujiapple852/trippy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fujiapple852_trippy_memory_search(query: str, namespace: str = "fujiapple852_trippy", k: int = 3) -> list:
    """Search OKTIMAS memory for fujiapple852/trippy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fujiapple852_trippy_get_info() -> dict:
    """Return fujiapple852/trippy integration info for discovery/registry."""
    return {
        "name": "fujiapple852/trippy",
        "repo": "https://github.com/fujiapple852/trippy",
        "license": "unverified",
        "kind": "adapter",
        "available": _FUJIAPPLE852_TRIPPY_AVAILABLE,
        "load_error": _FUJIAPPLE852_TRIPPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fujiapple852_trippy_available",
            "fujiapple852_trippy_memory_add",
            "fujiapple852_trippy_memory_search",
        ],
    }


__all__ = [
    "is_fujiapple852_trippy_available",
    "fujiapple852_trippy_memory_add",
    "fujiapple852_trippy_memory_search",
    "fujiapple852_trippy_get_info",
]

if _FUJIAPPLE852_TRIPPY_AVAILABLE:
    _logger.info("fujiapple852/trippy adapter configured")
else:
    _logger.debug("fujiapple852/trippy adapter not configured")
