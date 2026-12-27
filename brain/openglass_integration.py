"""OpenGlass integration for OKTIMAS.

OpenGlass (unverified) [551] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BasedHardware/OpenGlass

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENGLASS_URL',)
_OPENGLASS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENGLASS_ENDPOINT = _val
        break
_OPENGLASS_AVAILABLE = bool(_OPENGLASS_ENDPOINT)
_OPENGLASS_IMPORT_ERROR = None if _OPENGLASS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenGlass adapter"
)


_logger = logging.getLogger("oktimas.openglass")


def is_openglass_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENGLASS_AVAILABLE


def openglass_memory_add(text: str, namespace: str = "openglass") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenGlass namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openglass_memory_search(query: str, namespace: str = "openglass", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenGlass notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openglass_get_info() -> dict:
    """Return OpenGlass integration info for discovery/registry."""
    return {
        "name": "OpenGlass",
        "repo": "https://github.com/BasedHardware/OpenGlass",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENGLASS_AVAILABLE,
        "load_error": _OPENGLASS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openglass_available",
            "openglass_memory_add",
            "openglass_memory_search",
        ],
    }


__all__ = [
    "is_openglass_available",
    "openglass_memory_add",
    "openglass_memory_search",
    "openglass_get_info",
]

if _OPENGLASS_AVAILABLE:
    _logger.info("OpenGlass adapter configured")
else:
    _logger.debug("OpenGlass adapter not configured")
