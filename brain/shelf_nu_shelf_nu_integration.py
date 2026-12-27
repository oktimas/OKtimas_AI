"""shelf-nu/shelf.nu integration for OKTIMAS.

shelf-nu/shelf.nu (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shelf-nu/shelf.nu

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHELF_NU_SHELF_NU_URL',)
_SHELF_NU_SHELF_NU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHELF_NU_SHELF_NU_ENDPOINT = _val
        break
_SHELF_NU_SHELF_NU_AVAILABLE = bool(_SHELF_NU_SHELF_NU_ENDPOINT)
_SHELF_NU_SHELF_NU_IMPORT_ERROR = None if _SHELF_NU_SHELF_NU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shelf-nu/shelf.nu adapter"
)


_logger = logging.getLogger("oktimas.shelf_nu_shelf_nu")


def is_shelf_nu_shelf_nu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHELF_NU_SHELF_NU_AVAILABLE


def shelf_nu_shelf_nu_memory_add(text: str, namespace: str = "shelf_nu_shelf_nu") -> str:
    """Store a note in the OKTIMAS memory layer under the shelf-nu/shelf.nu namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shelf_nu_shelf_nu_memory_search(query: str, namespace: str = "shelf_nu_shelf_nu", k: int = 3) -> list:
    """Search OKTIMAS memory for shelf-nu/shelf.nu notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shelf_nu_shelf_nu_get_info() -> dict:
    """Return shelf-nu/shelf.nu integration info for discovery/registry."""
    return {
        "name": "shelf-nu/shelf.nu",
        "repo": "https://github.com/shelf-nu/shelf.nu",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHELF_NU_SHELF_NU_AVAILABLE,
        "load_error": _SHELF_NU_SHELF_NU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shelf_nu_shelf_nu_available",
            "shelf_nu_shelf_nu_memory_add",
            "shelf_nu_shelf_nu_memory_search",
        ],
    }


__all__ = [
    "is_shelf_nu_shelf_nu_available",
    "shelf_nu_shelf_nu_memory_add",
    "shelf_nu_shelf_nu_memory_search",
    "shelf_nu_shelf_nu_get_info",
]

if _SHELF_NU_SHELF_NU_AVAILABLE:
    _logger.info("shelf-nu/shelf.nu adapter configured")
else:
    _logger.debug("shelf-nu/shelf.nu adapter not configured")
