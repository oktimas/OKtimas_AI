"""GPTeam integration for OKTIMAS.

GPTeam (MIT) [2] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/101dotxyz/GPTeam

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPTEAM_URL',)
_GPTEAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPTEAM_ENDPOINT = _val
        break
_GPTEAM_AVAILABLE = bool(_GPTEAM_ENDPOINT)
_GPTEAM_IMPORT_ERROR = None if _GPTEAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GPTeam adapter"
)


_logger = logging.getLogger("oktimas.gpteam")


def is_gpteam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPTEAM_AVAILABLE


def gpteam_memory_add(text: str, namespace: str = "gpteam") -> str:
    """Store a note in the OKTIMAS memory layer under the GPTeam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpteam_memory_search(query: str, namespace: str = "gpteam", k: int = 3) -> list:
    """Search OKTIMAS memory for GPTeam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpteam_get_info() -> dict:
    """Return GPTeam integration info for discovery/registry."""
    return {
        "name": "GPTeam",
        "repo": "https://github.com/101dotxyz/GPTeam",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPTEAM_AVAILABLE,
        "load_error": _GPTEAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpteam_available",
            "gpteam_memory_add",
            "gpteam_memory_search",
        ],
    }


__all__ = [
    "is_gpteam_available",
    "gpteam_memory_add",
    "gpteam_memory_search",
    "gpteam_get_info",
]

if _GPTEAM_AVAILABLE:
    _logger.info("GPTeam adapter configured")
else:
    _logger.debug("GPTeam adapter not configured")
