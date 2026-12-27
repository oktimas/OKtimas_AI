"""jumpserver integration for OKTIMAS.

jumpserver (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jumpserver/jumpserver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JUMPSERVER_URL',)
_JUMPSERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JUMPSERVER_ENDPOINT = _val
        break
_JUMPSERVER_AVAILABLE = bool(_JUMPSERVER_ENDPOINT)
_JUMPSERVER_IMPORT_ERROR = None if _JUMPSERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jumpserver adapter"
)


_logger = logging.getLogger("oktimas.jumpserver")


def is_jumpserver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JUMPSERVER_AVAILABLE


def jumpserver_memory_add(text: str, namespace: str = "jumpserver") -> str:
    """Store a note in the OKTIMAS memory layer under the jumpserver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jumpserver_memory_search(query: str, namespace: str = "jumpserver", k: int = 3) -> list:
    """Search OKTIMAS memory for jumpserver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jumpserver_get_info() -> dict:
    """Return jumpserver integration info for discovery/registry."""
    return {
        "name": "jumpserver",
        "repo": "https://github.com/jumpserver/jumpserver",
        "license": "unverified",
        "kind": "adapter",
        "available": _JUMPSERVER_AVAILABLE,
        "load_error": _JUMPSERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jumpserver_available",
            "jumpserver_memory_add",
            "jumpserver_memory_search",
        ],
    }


__all__ = [
    "is_jumpserver_available",
    "jumpserver_memory_add",
    "jumpserver_memory_search",
    "jumpserver_get_info",
]

if _JUMPSERVER_AVAILABLE:
    _logger.info("jumpserver adapter configured")
else:
    _logger.debug("jumpserver adapter not configured")
