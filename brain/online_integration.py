"""Collabora Online integration for OKTIMAS.

Collabora Online (unverified) [652] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CollaboraOnline/online

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ONLINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ONLINE_ENDPOINT = _val
        break
_ONLINE_AVAILABLE = bool(_ONLINE_ENDPOINT)
_ONLINE_IMPORT_ERROR = None if _ONLINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Collabora Online adapter"
)


_logger = logging.getLogger("oktimas.online")


def is_online_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ONLINE_AVAILABLE


def online_memory_add(text: str, namespace: str = "online") -> str:
    """Store a note in the OKTIMAS memory layer under the Collabora Online namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def online_memory_search(query: str, namespace: str = "online", k: int = 3) -> list:
    """Search OKTIMAS memory for Collabora Online notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def online_get_info() -> dict:
    """Return Collabora Online integration info for discovery/registry."""
    return {
        "name": "Collabora Online",
        "repo": "https://github.com/CollaboraOnline/online",
        "license": "unverified",
        "kind": "adapter",
        "available": _ONLINE_AVAILABLE,
        "load_error": _ONLINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_online_available",
            "online_memory_add",
            "online_memory_search",
        ],
    }


__all__ = [
    "is_online_available",
    "online_memory_add",
    "online_memory_search",
    "online_get_info",
]

if _ONLINE_AVAILABLE:
    _logger.info("Collabora Online adapter configured")
else:
    _logger.debug("Collabora Online adapter not configured")
