"""OpenDroneMap integration for OKTIMAS.

OpenDroneMap (unverified) [859] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenDroneMap/ODM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ODM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ODM_ENDPOINT = _val
        break
_ODM_AVAILABLE = bool(_ODM_ENDPOINT)
_ODM_IMPORT_ERROR = None if _ODM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenDroneMap adapter"
)


_logger = logging.getLogger("oktimas.odm")


def is_odm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ODM_AVAILABLE


def odm_memory_add(text: str, namespace: str = "odm") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenDroneMap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def odm_memory_search(query: str, namespace: str = "odm", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenDroneMap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def odm_get_info() -> dict:
    """Return OpenDroneMap integration info for discovery/registry."""
    return {
        "name": "OpenDroneMap",
        "repo": "https://github.com/OpenDroneMap/ODM",
        "license": "unverified",
        "kind": "adapter",
        "available": _ODM_AVAILABLE,
        "load_error": _ODM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_odm_available",
            "odm_memory_add",
            "odm_memory_search",
        ],
    }


__all__ = [
    "is_odm_available",
    "odm_memory_add",
    "odm_memory_search",
    "odm_get_info",
]

if _ODM_AVAILABLE:
    _logger.info("OpenDroneMap adapter configured")
else:
    _logger.debug("OpenDroneMap adapter not configured")
