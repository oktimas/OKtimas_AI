"""modflowpy/flopy integration for OKTIMAS.

modflowpy/flopy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/modflowpy/flopy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODFLOWPY_FLOPY_URL',)
_MODFLOWPY_FLOPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODFLOWPY_FLOPY_ENDPOINT = _val
        break
_MODFLOWPY_FLOPY_AVAILABLE = bool(_MODFLOWPY_FLOPY_ENDPOINT)
_MODFLOWPY_FLOPY_IMPORT_ERROR = None if _MODFLOWPY_FLOPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the modflowpy/flopy adapter"
)


_logger = logging.getLogger("oktimas.modflowpy_flopy")


def is_modflowpy_flopy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODFLOWPY_FLOPY_AVAILABLE


def modflowpy_flopy_memory_add(text: str, namespace: str = "modflowpy_flopy") -> str:
    """Store a note in the OKTIMAS memory layer under the modflowpy/flopy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modflowpy_flopy_memory_search(query: str, namespace: str = "modflowpy_flopy", k: int = 3) -> list:
    """Search OKTIMAS memory for modflowpy/flopy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modflowpy_flopy_get_info() -> dict:
    """Return modflowpy/flopy integration info for discovery/registry."""
    return {
        "name": "modflowpy/flopy",
        "repo": "https://github.com/modflowpy/flopy",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODFLOWPY_FLOPY_AVAILABLE,
        "load_error": _MODFLOWPY_FLOPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_modflowpy_flopy_available",
            "modflowpy_flopy_memory_add",
            "modflowpy_flopy_memory_search",
        ],
    }


__all__ = [
    "is_modflowpy_flopy_available",
    "modflowpy_flopy_memory_add",
    "modflowpy_flopy_memory_search",
    "modflowpy_flopy_get_info",
]

if _MODFLOWPY_FLOPY_AVAILABLE:
    _logger.info("modflowpy/flopy adapter configured")
else:
    _logger.debug("modflowpy/flopy adapter not configured")
