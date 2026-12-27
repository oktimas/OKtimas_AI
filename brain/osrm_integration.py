"""OSRM integration for OKTIMAS.

Routing engine HTTP API.
https://github.com/Project-OSRM/osrm-backend

License: BSD-2-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OSRM_BASE_URL',)
_OSRM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OSRM_ENDPOINT = _val
        break
_OSRM_AVAILABLE = bool(_OSRM_ENDPOINT)
_OSRM_IMPORT_ERROR = None if _OSRM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OSRM adapter"
)


_logger = logging.getLogger("oktimas.osrm")


def is_osrm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OSRM_AVAILABLE


def osrm_memory_add(text: str, namespace: str = "osrm") -> str:
    """Store a note in the OKTIMAS memory layer under the OSRM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def osrm_memory_search(query: str, namespace: str = "osrm", k: int = 3) -> list:
    """Search OKTIMAS memory for OSRM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def osrm_get_info() -> dict:
    """Return OSRM integration info for discovery/registry."""
    return {
        "name": "OSRM",
        "repo": "https://github.com/Project-OSRM/osrm-backend",
        "license": "BSD-2-Clause",
        "kind": "adapter",
        "available": _OSRM_AVAILABLE,
        "load_error": _OSRM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_osrm_available",
            "osrm_memory_add",
            "osrm_memory_search",
        ],
    }


__all__ = [
    "is_osrm_available",
    "osrm_memory_add",
    "osrm_memory_search",
    "osrm_get_info",
]

if _OSRM_AVAILABLE:
    _logger.info("OSRM adapter configured")
else:
    _logger.debug("OSRM adapter not configured")
