"""Tailscale integration for OKTIMAS.

Tailscale (unverified) [266] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tailscale/tailscale

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAILSCALE_URL',)
_TAILSCALE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAILSCALE_ENDPOINT = _val
        break
_TAILSCALE_AVAILABLE = bool(_TAILSCALE_ENDPOINT)
_TAILSCALE_IMPORT_ERROR = None if _TAILSCALE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Tailscale adapter"
)


_logger = logging.getLogger("oktimas.tailscale")


def is_tailscale_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAILSCALE_AVAILABLE


def tailscale_memory_add(text: str, namespace: str = "tailscale") -> str:
    """Store a note in the OKTIMAS memory layer under the Tailscale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tailscale_memory_search(query: str, namespace: str = "tailscale", k: int = 3) -> list:
    """Search OKTIMAS memory for Tailscale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tailscale_get_info() -> dict:
    """Return Tailscale integration info for discovery/registry."""
    return {
        "name": "Tailscale",
        "repo": "https://github.com/tailscale/tailscale",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAILSCALE_AVAILABLE,
        "load_error": _TAILSCALE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tailscale_available",
            "tailscale_memory_add",
            "tailscale_memory_search",
        ],
    }


__all__ = [
    "is_tailscale_available",
    "tailscale_memory_add",
    "tailscale_memory_search",
    "tailscale_get_info",
]

if _TAILSCALE_AVAILABLE:
    _logger.info("Tailscale adapter configured")
else:
    _logger.debug("Tailscale adapter not configured")
