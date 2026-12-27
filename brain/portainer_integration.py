"""Portainer integration for OKTIMAS.

Portainer (unverified) [406] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/portainer/portainer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PORTAINER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PORTAINER_ENDPOINT = _val
        break
_PORTAINER_AVAILABLE = bool(_PORTAINER_ENDPOINT)
_PORTAINER_IMPORT_ERROR = None if _PORTAINER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Portainer adapter"
)


_logger = logging.getLogger("oktimas.portainer")


def is_portainer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PORTAINER_AVAILABLE


def portainer_memory_add(text: str, namespace: str = "portainer") -> str:
    """Store a note in the OKTIMAS memory layer under the Portainer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def portainer_memory_search(query: str, namespace: str = "portainer", k: int = 3) -> list:
    """Search OKTIMAS memory for Portainer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def portainer_get_info() -> dict:
    """Return Portainer integration info for discovery/registry."""
    return {
        "name": "Portainer",
        "repo": "https://github.com/portainer/portainer",
        "license": "unverified",
        "kind": "adapter",
        "available": _PORTAINER_AVAILABLE,
        "load_error": _PORTAINER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_portainer_available",
            "portainer_memory_add",
            "portainer_memory_search",
        ],
    }


__all__ = [
    "is_portainer_available",
    "portainer_memory_add",
    "portainer_memory_search",
    "portainer_get_info",
]

if _PORTAINER_AVAILABLE:
    _logger.info("Portainer adapter configured")
else:
    _logger.debug("Portainer adapter not configured")
