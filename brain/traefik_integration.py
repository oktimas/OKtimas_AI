"""Traefik integration for OKTIMAS.

Traefik (unverified) [387] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/traefik/traefik

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRAEFIK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRAEFIK_ENDPOINT = _val
        break
_TRAEFIK_AVAILABLE = bool(_TRAEFIK_ENDPOINT)
_TRAEFIK_IMPORT_ERROR = None if _TRAEFIK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Traefik adapter"
)


_logger = logging.getLogger("oktimas.traefik")


def is_traefik_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRAEFIK_AVAILABLE


def traefik_memory_add(text: str, namespace: str = "traefik") -> str:
    """Store a note in the OKTIMAS memory layer under the Traefik namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def traefik_memory_search(query: str, namespace: str = "traefik", k: int = 3) -> list:
    """Search OKTIMAS memory for Traefik notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def traefik_get_info() -> dict:
    """Return Traefik integration info for discovery/registry."""
    return {
        "name": "Traefik",
        "repo": "https://github.com/traefik/traefik",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRAEFIK_AVAILABLE,
        "load_error": _TRAEFIK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_traefik_available",
            "traefik_memory_add",
            "traefik_memory_search",
        ],
    }


__all__ = [
    "is_traefik_available",
    "traefik_memory_add",
    "traefik_memory_search",
    "traefik_get_info",
]

if _TRAEFIK_AVAILABLE:
    _logger.info("Traefik adapter configured")
else:
    _logger.debug("Traefik adapter not configured")
