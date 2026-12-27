"""OpenCost integration for OKTIMAS.

OpenCost (unverified) [395] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencost/opencost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCOST_URL',)
_OPENCOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCOST_ENDPOINT = _val
        break
_OPENCOST_AVAILABLE = bool(_OPENCOST_ENDPOINT)
_OPENCOST_IMPORT_ERROR = None if _OPENCOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCost adapter"
)


_logger = logging.getLogger("oktimas.opencost")


def is_opencost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCOST_AVAILABLE


def opencost_memory_add(text: str, namespace: str = "opencost") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencost_memory_search(query: str, namespace: str = "opencost", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencost_get_info() -> dict:
    """Return OpenCost integration info for discovery/registry."""
    return {
        "name": "OpenCost",
        "repo": "https://github.com/opencost/opencost",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCOST_AVAILABLE,
        "load_error": _OPENCOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencost_available",
            "opencost_memory_add",
            "opencost_memory_search",
        ],
    }


__all__ = [
    "is_opencost_available",
    "opencost_memory_add",
    "opencost_memory_search",
    "opencost_get_info",
]

if _OPENCOST_AVAILABLE:
    _logger.info("OpenCost adapter configured")
else:
    _logger.debug("OpenCost adapter not configured")
