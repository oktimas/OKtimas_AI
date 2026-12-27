"""VidBee integration for OKTIMAS.

VidBee (MIT) [33] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nexmoe/VidBee

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIDBEE_URL',)
_VIDBEE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIDBEE_ENDPOINT = _val
        break
_VIDBEE_AVAILABLE = bool(_VIDBEE_ENDPOINT)
_VIDBEE_IMPORT_ERROR = None if _VIDBEE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VidBee adapter"
)


_logger = logging.getLogger("oktimas.vidbee")


def is_vidbee_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIDBEE_AVAILABLE


def vidbee_memory_add(text: str, namespace: str = "vidbee") -> str:
    """Store a note in the OKTIMAS memory layer under the VidBee namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vidbee_memory_search(query: str, namespace: str = "vidbee", k: int = 3) -> list:
    """Search OKTIMAS memory for VidBee notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vidbee_get_info() -> dict:
    """Return VidBee integration info for discovery/registry."""
    return {
        "name": "VidBee",
        "repo": "https://github.com/nexmoe/VidBee",
        "license": "MIT",
        "kind": "adapter",
        "available": _VIDBEE_AVAILABLE,
        "load_error": _VIDBEE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vidbee_available",
            "vidbee_memory_add",
            "vidbee_memory_search",
        ],
    }


__all__ = [
    "is_vidbee_available",
    "vidbee_memory_add",
    "vidbee_memory_search",
    "vidbee_get_info",
]

if _VIDBEE_AVAILABLE:
    _logger.info("VidBee adapter configured")
else:
    _logger.debug("VidBee adapter not configured")
