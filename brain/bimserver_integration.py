"""BIMserver integration for OKTIMAS.

BIMserver (unverified) [875] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensourceBIM/BIMserver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIMSERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIMSERVER_ENDPOINT = _val
        break
_BIMSERVER_AVAILABLE = bool(_BIMSERVER_ENDPOINT)
_BIMSERVER_IMPORT_ERROR = None if _BIMSERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BIMserver adapter"
)


_logger = logging.getLogger("oktimas.bimserver")


def is_bimserver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIMSERVER_AVAILABLE


def bimserver_memory_add(text: str, namespace: str = "bimserver") -> str:
    """Store a note in the OKTIMAS memory layer under the BIMserver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bimserver_memory_search(query: str, namespace: str = "bimserver", k: int = 3) -> list:
    """Search OKTIMAS memory for BIMserver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bimserver_get_info() -> dict:
    """Return BIMserver integration info for discovery/registry."""
    return {
        "name": "BIMserver",
        "repo": "https://github.com/opensourceBIM/BIMserver",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIMSERVER_AVAILABLE,
        "load_error": _BIMSERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bimserver_available",
            "bimserver_memory_add",
            "bimserver_memory_search",
        ],
    }


__all__ = [
    "is_bimserver_available",
    "bimserver_memory_add",
    "bimserver_memory_search",
    "bimserver_get_info",
]

if _BIMSERVER_AVAILABLE:
    _logger.info("BIMserver adapter configured")
else:
    _logger.debug("BIMserver adapter not configured")
