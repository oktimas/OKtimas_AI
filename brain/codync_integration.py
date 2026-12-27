"""Codync integration for OKTIMAS.

Codync (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leepokai/Codync

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODYNC_URL',)
_CODYNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODYNC_ENDPOINT = _val
        break
_CODYNC_AVAILABLE = bool(_CODYNC_ENDPOINT)
_CODYNC_IMPORT_ERROR = None if _CODYNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Codync adapter"
)


_logger = logging.getLogger("oktimas.codync")


def is_codync_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODYNC_AVAILABLE


def codync_memory_add(text: str, namespace: str = "codync") -> str:
    """Store a note in the OKTIMAS memory layer under the Codync namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codync_memory_search(query: str, namespace: str = "codync", k: int = 3) -> list:
    """Search OKTIMAS memory for Codync notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codync_get_info() -> dict:
    """Return Codync integration info for discovery/registry."""
    return {
        "name": "Codync",
        "repo": "https://github.com/leepokai/Codync",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODYNC_AVAILABLE,
        "load_error": _CODYNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codync_available",
            "codync_memory_add",
            "codync_memory_search",
        ],
    }


__all__ = [
    "is_codync_available",
    "codync_memory_add",
    "codync_memory_search",
    "codync_get_info",
]

if _CODYNC_AVAILABLE:
    _logger.info("Codync adapter configured")
else:
    _logger.debug("Codync adapter not configured")
