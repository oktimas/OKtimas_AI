"""xrdp integration for OKTIMAS.

xrdp (unverified) [63] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/neutrinolabs/xrdp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XRDP_URL',)
_XRDP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XRDP_ENDPOINT = _val
        break
_XRDP_AVAILABLE = bool(_XRDP_ENDPOINT)
_XRDP_IMPORT_ERROR = None if _XRDP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xrdp adapter"
)


_logger = logging.getLogger("oktimas.xrdp")


def is_xrdp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XRDP_AVAILABLE


def xrdp_memory_add(text: str, namespace: str = "xrdp") -> str:
    """Store a note in the OKTIMAS memory layer under the xrdp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xrdp_memory_search(query: str, namespace: str = "xrdp", k: int = 3) -> list:
    """Search OKTIMAS memory for xrdp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xrdp_get_info() -> dict:
    """Return xrdp integration info for discovery/registry."""
    return {
        "name": "xrdp",
        "repo": "https://github.com/neutrinolabs/xrdp",
        "license": "unverified",
        "kind": "adapter",
        "available": _XRDP_AVAILABLE,
        "load_error": _XRDP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xrdp_available",
            "xrdp_memory_add",
            "xrdp_memory_search",
        ],
    }


__all__ = [
    "is_xrdp_available",
    "xrdp_memory_add",
    "xrdp_memory_search",
    "xrdp_get_info",
]

if _XRDP_AVAILABLE:
    _logger.info("xrdp adapter configured")
else:
    _logger.debug("xrdp adapter not configured")
