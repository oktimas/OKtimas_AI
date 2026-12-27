"""OpenMAIC integration for OKTIMAS.

OpenMAIC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THU-MAIC/OpenMAIC

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMAIC_URL',)
_OPENMAIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMAIC_ENDPOINT = _val
        break
_OPENMAIC_AVAILABLE = bool(_OPENMAIC_ENDPOINT)
_OPENMAIC_IMPORT_ERROR = None if _OPENMAIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenMAIC adapter"
)


_logger = logging.getLogger("oktimas.openmaic")


def is_openmaic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMAIC_AVAILABLE


def openmaic_memory_add(text: str, namespace: str = "openmaic") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMAIC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmaic_memory_search(query: str, namespace: str = "openmaic", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMAIC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmaic_get_info() -> dict:
    """Return OpenMAIC integration info for discovery/registry."""
    return {
        "name": "OpenMAIC",
        "repo": "https://github.com/THU-MAIC/OpenMAIC",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMAIC_AVAILABLE,
        "load_error": _OPENMAIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmaic_available",
            "openmaic_memory_add",
            "openmaic_memory_search",
        ],
    }


__all__ = [
    "is_openmaic_available",
    "openmaic_memory_add",
    "openmaic_memory_search",
    "openmaic_get_info",
]

if _OPENMAIC_AVAILABLE:
    _logger.info("OpenMAIC adapter configured")
else:
    _logger.debug("OpenMAIC adapter not configured")
