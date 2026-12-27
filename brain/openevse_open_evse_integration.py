"""OpenEVSE/open_evse integration for OKTIMAS.

OpenEVSE/open_evse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenEVSE/open_evse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENEVSE_OPEN_EVSE_URL',)
_OPENEVSE_OPEN_EVSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEVSE_OPEN_EVSE_ENDPOINT = _val
        break
_OPENEVSE_OPEN_EVSE_AVAILABLE = bool(_OPENEVSE_OPEN_EVSE_ENDPOINT)
_OPENEVSE_OPEN_EVSE_IMPORT_ERROR = None if _OPENEVSE_OPEN_EVSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenEVSE/open_evse adapter"
)


_logger = logging.getLogger("oktimas.openevse_open_evse")


def is_openevse_open_evse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEVSE_OPEN_EVSE_AVAILABLE


def openevse_open_evse_memory_add(text: str, namespace: str = "openevse_open_evse") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenEVSE/open_evse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openevse_open_evse_memory_search(query: str, namespace: str = "openevse_open_evse", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenEVSE/open_evse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openevse_open_evse_get_info() -> dict:
    """Return OpenEVSE/open_evse integration info for discovery/registry."""
    return {
        "name": "OpenEVSE/open_evse",
        "repo": "https://github.com/OpenEVSE/open_evse",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEVSE_OPEN_EVSE_AVAILABLE,
        "load_error": _OPENEVSE_OPEN_EVSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openevse_open_evse_available",
            "openevse_open_evse_memory_add",
            "openevse_open_evse_memory_search",
        ],
    }


__all__ = [
    "is_openevse_open_evse_available",
    "openevse_open_evse_memory_add",
    "openevse_open_evse_memory_search",
    "openevse_open_evse_get_info",
]

if _OPENEVSE_OPEN_EVSE_AVAILABLE:
    _logger.info("OpenEVSE/open_evse adapter configured")
else:
    _logger.debug("OpenEVSE/open_evse adapter not configured")
