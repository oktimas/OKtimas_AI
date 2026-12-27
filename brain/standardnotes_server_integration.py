"""standardnotes/server integration for OKTIMAS.

standardnotes/server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/standardnotes/server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STANDARDNOTES_SERVER_URL',)
_STANDARDNOTES_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STANDARDNOTES_SERVER_ENDPOINT = _val
        break
_STANDARDNOTES_SERVER_AVAILABLE = bool(_STANDARDNOTES_SERVER_ENDPOINT)
_STANDARDNOTES_SERVER_IMPORT_ERROR = None if _STANDARDNOTES_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the standardnotes/server adapter"
)


_logger = logging.getLogger("oktimas.standardnotes_server")


def is_standardnotes_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STANDARDNOTES_SERVER_AVAILABLE


def standardnotes_server_memory_add(text: str, namespace: str = "standardnotes_server") -> str:
    """Store a note in the OKTIMAS memory layer under the standardnotes/server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def standardnotes_server_memory_search(query: str, namespace: str = "standardnotes_server", k: int = 3) -> list:
    """Search OKTIMAS memory for standardnotes/server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def standardnotes_server_get_info() -> dict:
    """Return standardnotes/server integration info for discovery/registry."""
    return {
        "name": "standardnotes/server",
        "repo": "https://github.com/standardnotes/server",
        "license": "unverified",
        "kind": "adapter",
        "available": _STANDARDNOTES_SERVER_AVAILABLE,
        "load_error": _STANDARDNOTES_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_standardnotes_server_available",
            "standardnotes_server_memory_add",
            "standardnotes_server_memory_search",
        ],
    }


__all__ = [
    "is_standardnotes_server_available",
    "standardnotes_server_memory_add",
    "standardnotes_server_memory_search",
    "standardnotes_server_get_info",
]

if _STANDARDNOTES_SERVER_AVAILABLE:
    _logger.info("standardnotes/server adapter configured")
else:
    _logger.debug("standardnotes/server adapter not configured")
