"""AReaL integration for OKTIMAS.

AReaL (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/areal-project/areal

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AREAL_PROJECT_AREAL_URL',)
_AREAL_PROJECT_AREAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AREAL_PROJECT_AREAL_ENDPOINT = _val
        break
_AREAL_PROJECT_AREAL_AVAILABLE = bool(_AREAL_PROJECT_AREAL_ENDPOINT)
_AREAL_PROJECT_AREAL_IMPORT_ERROR = None if _AREAL_PROJECT_AREAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AReaL adapter"
)


_logger = logging.getLogger("oktimas.areal_project_areal")


def is_areal_project_areal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AREAL_PROJECT_AREAL_AVAILABLE


def areal_project_areal_memory_add(text: str, namespace: str = "areal_project_areal") -> str:
    """Store a note in the OKTIMAS memory layer under the AReaL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def areal_project_areal_memory_search(query: str, namespace: str = "areal_project_areal", k: int = 3) -> list:
    """Search OKTIMAS memory for AReaL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def areal_project_areal_get_info() -> dict:
    """Return AReaL integration info for discovery/registry."""
    return {
        "name": "AReaL",
        "repo": "https://github.com/areal-project/areal",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AREAL_PROJECT_AREAL_AVAILABLE,
        "load_error": _AREAL_PROJECT_AREAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_areal_project_areal_available",
            "areal_project_areal_memory_add",
            "areal_project_areal_memory_search",
        ],
    }


__all__ = [
    "is_areal_project_areal_available",
    "areal_project_areal_memory_add",
    "areal_project_areal_memory_search",
    "areal_project_areal_get_info",
]

if _AREAL_PROJECT_AREAL_AVAILABLE:
    _logger.info("AReaL adapter configured")
else:
    _logger.debug("AReaL adapter not configured")
