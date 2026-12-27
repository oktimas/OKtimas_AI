"""dokploy integration for OKTIMAS.

dokploy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Dokploy/dokploy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOKPLOY_URL',)
_DOKPLOY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOKPLOY_ENDPOINT = _val
        break
_DOKPLOY_AVAILABLE = bool(_DOKPLOY_ENDPOINT)
_DOKPLOY_IMPORT_ERROR = None if _DOKPLOY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dokploy adapter"
)


_logger = logging.getLogger("oktimas.dokploy")


def is_dokploy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOKPLOY_AVAILABLE


def dokploy_memory_add(text: str, namespace: str = "dokploy") -> str:
    """Store a note in the OKTIMAS memory layer under the dokploy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dokploy_memory_search(query: str, namespace: str = "dokploy", k: int = 3) -> list:
    """Search OKTIMAS memory for dokploy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dokploy_get_info() -> dict:
    """Return dokploy integration info for discovery/registry."""
    return {
        "name": "dokploy",
        "repo": "https://github.com/Dokploy/dokploy",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOKPLOY_AVAILABLE,
        "load_error": _DOKPLOY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dokploy_available",
            "dokploy_memory_add",
            "dokploy_memory_search",
        ],
    }


__all__ = [
    "is_dokploy_available",
    "dokploy_memory_add",
    "dokploy_memory_search",
    "dokploy_get_info",
]

if _DOKPLOY_AVAILABLE:
    _logger.info("dokploy adapter configured")
else:
    _logger.debug("dokploy adapter not configured")
