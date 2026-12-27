"""MISP/MISP integration for OKTIMAS.

MISP/MISP (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/misp/misp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MISP_MISP_URL',)
_MISP_MISP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MISP_MISP_ENDPOINT = _val
        break
_MISP_MISP_AVAILABLE = bool(_MISP_MISP_ENDPOINT)
_MISP_MISP_IMPORT_ERROR = None if _MISP_MISP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MISP/MISP adapter"
)


_logger = logging.getLogger("oktimas.misp_misp")


def is_misp_misp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MISP_MISP_AVAILABLE


def misp_misp_memory_add(text: str, namespace: str = "misp_misp") -> str:
    """Store a note in the OKTIMAS memory layer under the MISP/MISP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def misp_misp_memory_search(query: str, namespace: str = "misp_misp", k: int = 3) -> list:
    """Search OKTIMAS memory for MISP/MISP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def misp_misp_get_info() -> dict:
    """Return MISP/MISP integration info for discovery/registry."""
    return {
        "name": "MISP/MISP",
        "repo": "https://github.com/misp/misp",
        "license": "unverified",
        "kind": "adapter",
        "available": _MISP_MISP_AVAILABLE,
        "load_error": _MISP_MISP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_misp_misp_available",
            "misp_misp_memory_add",
            "misp_misp_memory_search",
        ],
    }


__all__ = [
    "is_misp_misp_available",
    "misp_misp_memory_add",
    "misp_misp_memory_search",
    "misp_misp_get_info",
]

if _MISP_MISP_AVAILABLE:
    _logger.info("MISP/MISP adapter configured")
else:
    _logger.debug("MISP/MISP adapter not configured")
