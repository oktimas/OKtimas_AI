"""OpenFOAM integration for OKTIMAS.

OpenFOAM (unverified) [882] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenFOAM/OpenFOAM-dev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENFOAM_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFOAM_DEV_ENDPOINT = _val
        break
_OPENFOAM_DEV_AVAILABLE = bool(_OPENFOAM_DEV_ENDPOINT)
_OPENFOAM_DEV_IMPORT_ERROR = None if _OPENFOAM_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenFOAM adapter"
)


_logger = logging.getLogger("oktimas.openfoam_dev")


def is_openfoam_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFOAM_DEV_AVAILABLE


def openfoam_dev_memory_add(text: str, namespace: str = "openfoam_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFOAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfoam_dev_memory_search(query: str, namespace: str = "openfoam_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFOAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfoam_dev_get_info() -> dict:
    """Return OpenFOAM integration info for discovery/registry."""
    return {
        "name": "OpenFOAM",
        "repo": "https://github.com/OpenFOAM/OpenFOAM-dev",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFOAM_DEV_AVAILABLE,
        "load_error": _OPENFOAM_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfoam_dev_available",
            "openfoam_dev_memory_add",
            "openfoam_dev_memory_search",
        ],
    }


__all__ = [
    "is_openfoam_dev_available",
    "openfoam_dev_memory_add",
    "openfoam_dev_memory_search",
    "openfoam_dev_get_info",
]

if _OPENFOAM_DEV_AVAILABLE:
    _logger.info("OpenFOAM adapter configured")
else:
    _logger.debug("OpenFOAM adapter not configured")
