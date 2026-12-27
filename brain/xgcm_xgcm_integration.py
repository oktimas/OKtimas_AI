"""xgcm/xgcm integration for OKTIMAS.

xgcm/xgcm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xgcm/xgcm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XGCM_XGCM_URL',)
_XGCM_XGCM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XGCM_XGCM_ENDPOINT = _val
        break
_XGCM_XGCM_AVAILABLE = bool(_XGCM_XGCM_ENDPOINT)
_XGCM_XGCM_IMPORT_ERROR = None if _XGCM_XGCM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xgcm/xgcm adapter"
)


_logger = logging.getLogger("oktimas.xgcm_xgcm")


def is_xgcm_xgcm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XGCM_XGCM_AVAILABLE


def xgcm_xgcm_memory_add(text: str, namespace: str = "xgcm_xgcm") -> str:
    """Store a note in the OKTIMAS memory layer under the xgcm/xgcm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xgcm_xgcm_memory_search(query: str, namespace: str = "xgcm_xgcm", k: int = 3) -> list:
    """Search OKTIMAS memory for xgcm/xgcm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xgcm_xgcm_get_info() -> dict:
    """Return xgcm/xgcm integration info for discovery/registry."""
    return {
        "name": "xgcm/xgcm",
        "repo": "https://github.com/xgcm/xgcm",
        "license": "unverified",
        "kind": "adapter",
        "available": _XGCM_XGCM_AVAILABLE,
        "load_error": _XGCM_XGCM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xgcm_xgcm_available",
            "xgcm_xgcm_memory_add",
            "xgcm_xgcm_memory_search",
        ],
    }


__all__ = [
    "is_xgcm_xgcm_available",
    "xgcm_xgcm_memory_add",
    "xgcm_xgcm_memory_search",
    "xgcm_xgcm_get_info",
]

if _XGCM_XGCM_AVAILABLE:
    _logger.info("xgcm/xgcm adapter configured")
else:
    _logger.debug("xgcm/xgcm adapter not configured")
