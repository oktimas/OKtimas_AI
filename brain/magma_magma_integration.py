"""magma/magma integration for OKTIMAS.

magma/magma (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/magma/magma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAGMA_MAGMA_URL',)
_MAGMA_MAGMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAGMA_MAGMA_ENDPOINT = _val
        break
_MAGMA_MAGMA_AVAILABLE = bool(_MAGMA_MAGMA_ENDPOINT)
_MAGMA_MAGMA_IMPORT_ERROR = None if _MAGMA_MAGMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the magma/magma adapter"
)


_logger = logging.getLogger("oktimas.magma_magma")


def is_magma_magma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAGMA_MAGMA_AVAILABLE


def magma_magma_memory_add(text: str, namespace: str = "magma_magma") -> str:
    """Store a note in the OKTIMAS memory layer under the magma/magma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magma_magma_memory_search(query: str, namespace: str = "magma_magma", k: int = 3) -> list:
    """Search OKTIMAS memory for magma/magma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magma_magma_get_info() -> dict:
    """Return magma/magma integration info for discovery/registry."""
    return {
        "name": "magma/magma",
        "repo": "https://github.com/magma/magma",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAGMA_MAGMA_AVAILABLE,
        "load_error": _MAGMA_MAGMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_magma_magma_available",
            "magma_magma_memory_add",
            "magma_magma_memory_search",
        ],
    }


__all__ = [
    "is_magma_magma_available",
    "magma_magma_memory_add",
    "magma_magma_memory_search",
    "magma_magma_get_info",
]

if _MAGMA_MAGMA_AVAILABLE:
    _logger.info("magma/magma adapter configured")
else:
    _logger.debug("magma/magma adapter not configured")
