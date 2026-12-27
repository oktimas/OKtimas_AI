"""dxli94/WLASL integration for OKTIMAS.

dxli94/WLASL (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dxli94/WLASL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DXLI94_WLASL_URL',)
_DXLI94_WLASL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DXLI94_WLASL_ENDPOINT = _val
        break
_DXLI94_WLASL_AVAILABLE = bool(_DXLI94_WLASL_ENDPOINT)
_DXLI94_WLASL_IMPORT_ERROR = None if _DXLI94_WLASL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dxli94/WLASL adapter"
)


_logger = logging.getLogger("oktimas.dxli94_wlasl")


def is_dxli94_wlasl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DXLI94_WLASL_AVAILABLE


def dxli94_wlasl_memory_add(text: str, namespace: str = "dxli94_wlasl") -> str:
    """Store a note in the OKTIMAS memory layer under the dxli94/WLASL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dxli94_wlasl_memory_search(query: str, namespace: str = "dxli94_wlasl", k: int = 3) -> list:
    """Search OKTIMAS memory for dxli94/WLASL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dxli94_wlasl_get_info() -> dict:
    """Return dxli94/WLASL integration info for discovery/registry."""
    return {
        "name": "dxli94/WLASL",
        "repo": "https://github.com/dxli94/WLASL",
        "license": "unverified",
        "kind": "adapter",
        "available": _DXLI94_WLASL_AVAILABLE,
        "load_error": _DXLI94_WLASL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dxli94_wlasl_available",
            "dxli94_wlasl_memory_add",
            "dxli94_wlasl_memory_search",
        ],
    }


__all__ = [
    "is_dxli94_wlasl_available",
    "dxli94_wlasl_memory_add",
    "dxli94_wlasl_memory_search",
    "dxli94_wlasl_get_info",
]

if _DXLI94_WLASL_AVAILABLE:
    _logger.info("dxli94/WLASL adapter configured")
else:
    _logger.debug("dxli94/WLASL adapter not configured")
