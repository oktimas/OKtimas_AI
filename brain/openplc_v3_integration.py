"""OpenPLC integration for OKTIMAS.

OpenPLC (unverified) [806] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thiagoralves/OpenPLC_v3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENPLC_V3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPLC_V3_ENDPOINT = _val
        break
_OPENPLC_V3_AVAILABLE = bool(_OPENPLC_V3_ENDPOINT)
_OPENPLC_V3_IMPORT_ERROR = None if _OPENPLC_V3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenPLC adapter"
)


_logger = logging.getLogger("oktimas.openplc_v3")


def is_openplc_v3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPLC_V3_AVAILABLE


def openplc_v3_memory_add(text: str, namespace: str = "openplc_v3") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenPLC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openplc_v3_memory_search(query: str, namespace: str = "openplc_v3", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenPLC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openplc_v3_get_info() -> dict:
    """Return OpenPLC integration info for discovery/registry."""
    return {
        "name": "OpenPLC",
        "repo": "https://github.com/thiagoralves/OpenPLC_v3",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPLC_V3_AVAILABLE,
        "load_error": _OPENPLC_V3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openplc_v3_available",
            "openplc_v3_memory_add",
            "openplc_v3_memory_search",
        ],
    }


__all__ = [
    "is_openplc_v3_available",
    "openplc_v3_memory_add",
    "openplc_v3_memory_search",
    "openplc_v3_get_info",
]

if _OPENPLC_V3_AVAILABLE:
    _logger.info("OpenPLC adapter configured")
else:
    _logger.debug("OpenPLC adapter not configured")
