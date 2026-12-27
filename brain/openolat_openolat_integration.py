"""OpenOLAT/OpenOLAT integration for OKTIMAS.

OpenOLAT/OpenOLAT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenOLAT/OpenOLAT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENOLAT_OPENOLAT_URL',)
_OPENOLAT_OPENOLAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENOLAT_OPENOLAT_ENDPOINT = _val
        break
_OPENOLAT_OPENOLAT_AVAILABLE = bool(_OPENOLAT_OPENOLAT_ENDPOINT)
_OPENOLAT_OPENOLAT_IMPORT_ERROR = None if _OPENOLAT_OPENOLAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenOLAT/OpenOLAT adapter"
)


_logger = logging.getLogger("oktimas.openolat_openolat")


def is_openolat_openolat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENOLAT_OPENOLAT_AVAILABLE


def openolat_openolat_memory_add(text: str, namespace: str = "openolat_openolat") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenOLAT/OpenOLAT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openolat_openolat_memory_search(query: str, namespace: str = "openolat_openolat", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenOLAT/OpenOLAT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openolat_openolat_get_info() -> dict:
    """Return OpenOLAT/OpenOLAT integration info for discovery/registry."""
    return {
        "name": "OpenOLAT/OpenOLAT",
        "repo": "https://github.com/OpenOLAT/OpenOLAT",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENOLAT_OPENOLAT_AVAILABLE,
        "load_error": _OPENOLAT_OPENOLAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openolat_openolat_available",
            "openolat_openolat_memory_add",
            "openolat_openolat_memory_search",
        ],
    }


__all__ = [
    "is_openolat_openolat_available",
    "openolat_openolat_memory_add",
    "openolat_openolat_memory_search",
    "openolat_openolat_get_info",
]

if _OPENOLAT_OPENOLAT_AVAILABLE:
    _logger.info("OpenOLAT/OpenOLAT adapter configured")
else:
    _logger.debug("OpenOLAT/OpenOLAT adapter not configured")
