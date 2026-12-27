"""OpenEMS/openems integration for OKTIMAS.

OpenEMS/openems (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openems/openems

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENEMS_OPENEMS_URL',)
_OPENEMS_OPENEMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEMS_OPENEMS_ENDPOINT = _val
        break
_OPENEMS_OPENEMS_AVAILABLE = bool(_OPENEMS_OPENEMS_ENDPOINT)
_OPENEMS_OPENEMS_IMPORT_ERROR = None if _OPENEMS_OPENEMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenEMS/openems adapter"
)


_logger = logging.getLogger("oktimas.openems_openems")


def is_openems_openems_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEMS_OPENEMS_AVAILABLE


def openems_openems_memory_add(text: str, namespace: str = "openems_openems") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenEMS/openems namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openems_openems_memory_search(query: str, namespace: str = "openems_openems", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenEMS/openems notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openems_openems_get_info() -> dict:
    """Return OpenEMS/openems integration info for discovery/registry."""
    return {
        "name": "OpenEMS/openems",
        "repo": "https://github.com/openems/openems",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEMS_OPENEMS_AVAILABLE,
        "load_error": _OPENEMS_OPENEMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openems_openems_available",
            "openems_openems_memory_add",
            "openems_openems_memory_search",
        ],
    }


__all__ = [
    "is_openems_openems_available",
    "openems_openems_memory_add",
    "openems_openems_memory_search",
    "openems_openems_get_info",
]

if _OPENEMS_OPENEMS_AVAILABLE:
    _logger.info("OpenEMS/openems adapter configured")
else:
    _logger.debug("OpenEMS/openems adapter not configured")
