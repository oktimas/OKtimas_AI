"""openwfm/wrfxpy integration for OKTIMAS.

openwfm/wrfxpy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openwfm/wrfxpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWFM_WRFXPY_URL',)
_OPENWFM_WRFXPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWFM_WRFXPY_ENDPOINT = _val
        break
_OPENWFM_WRFXPY_AVAILABLE = bool(_OPENWFM_WRFXPY_ENDPOINT)
_OPENWFM_WRFXPY_IMPORT_ERROR = None if _OPENWFM_WRFXPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openwfm/wrfxpy adapter"
)


_logger = logging.getLogger("oktimas.openwfm_wrfxpy")


def is_openwfm_wrfxpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWFM_WRFXPY_AVAILABLE


def openwfm_wrfxpy_memory_add(text: str, namespace: str = "openwfm_wrfxpy") -> str:
    """Store a note in the OKTIMAS memory layer under the openwfm/wrfxpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwfm_wrfxpy_memory_search(query: str, namespace: str = "openwfm_wrfxpy", k: int = 3) -> list:
    """Search OKTIMAS memory for openwfm/wrfxpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwfm_wrfxpy_get_info() -> dict:
    """Return openwfm/wrfxpy integration info for discovery/registry."""
    return {
        "name": "openwfm/wrfxpy",
        "repo": "https://github.com/openwfm/wrfxpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWFM_WRFXPY_AVAILABLE,
        "load_error": _OPENWFM_WRFXPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwfm_wrfxpy_available",
            "openwfm_wrfxpy_memory_add",
            "openwfm_wrfxpy_memory_search",
        ],
    }


__all__ = [
    "is_openwfm_wrfxpy_available",
    "openwfm_wrfxpy_memory_add",
    "openwfm_wrfxpy_memory_search",
    "openwfm_wrfxpy_get_info",
]

if _OPENWFM_WRFXPY_AVAILABLE:
    _logger.info("openwfm/wrfxpy adapter configured")
else:
    _logger.debug("openwfm/wrfxpy adapter not configured")
