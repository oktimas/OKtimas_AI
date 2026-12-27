"""OpenSees integration for OKTIMAS.

OpenSees (unverified) [891] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSees/OpenSees

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSEES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSEES_ENDPOINT = _val
        break
_OPENSEES_AVAILABLE = bool(_OPENSEES_ENDPOINT)
_OPENSEES_IMPORT_ERROR = None if _OPENSEES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSees adapter"
)


_logger = logging.getLogger("oktimas.opensees")


def is_opensees_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSEES_AVAILABLE


def opensees_memory_add(text: str, namespace: str = "opensees") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSees namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensees_memory_search(query: str, namespace: str = "opensees", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSees notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensees_get_info() -> dict:
    """Return OpenSees integration info for discovery/registry."""
    return {
        "name": "OpenSees",
        "repo": "https://github.com/OpenSees/OpenSees",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSEES_AVAILABLE,
        "load_error": _OPENSEES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensees_available",
            "opensees_memory_add",
            "opensees_memory_search",
        ],
    }


__all__ = [
    "is_opensees_available",
    "opensees_memory_add",
    "opensees_memory_search",
    "opensees_get_info",
]

if _OPENSEES_AVAILABLE:
    _logger.info("OpenSees adapter configured")
else:
    _logger.debug("OpenSees adapter not configured")
