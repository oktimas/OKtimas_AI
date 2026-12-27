"""Caddy integration for OKTIMAS.

Caddy (unverified) [388] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/caddyserver/caddy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CADDY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CADDY_ENDPOINT = _val
        break
_CADDY_AVAILABLE = bool(_CADDY_ENDPOINT)
_CADDY_IMPORT_ERROR = None if _CADDY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Caddy adapter"
)


_logger = logging.getLogger("oktimas.caddy")


def is_caddy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CADDY_AVAILABLE


def caddy_memory_add(text: str, namespace: str = "caddy") -> str:
    """Store a note in the OKTIMAS memory layer under the Caddy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def caddy_memory_search(query: str, namespace: str = "caddy", k: int = 3) -> list:
    """Search OKTIMAS memory for Caddy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def caddy_get_info() -> dict:
    """Return Caddy integration info for discovery/registry."""
    return {
        "name": "Caddy",
        "repo": "https://github.com/caddyserver/caddy",
        "license": "unverified",
        "kind": "adapter",
        "available": _CADDY_AVAILABLE,
        "load_error": _CADDY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_caddy_available",
            "caddy_memory_add",
            "caddy_memory_search",
        ],
    }


__all__ = [
    "is_caddy_available",
    "caddy_memory_add",
    "caddy_memory_search",
    "caddy_get_info",
]

if _CADDY_AVAILABLE:
    _logger.info("Caddy adapter configured")
else:
    _logger.debug("Caddy adapter not configured")
