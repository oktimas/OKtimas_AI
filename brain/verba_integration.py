"""Verba integration for OKTIMAS.

Verba (BSD-3-Clause) [B258] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/weaviate/Verba

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VERBA_URL',)
_VERBA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VERBA_ENDPOINT = _val
        break
_VERBA_AVAILABLE = bool(_VERBA_ENDPOINT)
_VERBA_IMPORT_ERROR = None if _VERBA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Verba adapter"
)


_logger = logging.getLogger("oktimas.verba")


def is_verba_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VERBA_AVAILABLE


def verba_memory_add(text: str, namespace: str = "verba") -> str:
    """Store a note in the OKTIMAS memory layer under the Verba namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def verba_memory_search(query: str, namespace: str = "verba", k: int = 3) -> list:
    """Search OKTIMAS memory for Verba notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def verba_get_info() -> dict:
    """Return Verba integration info for discovery/registry."""
    return {
        "name": "Verba",
        "repo": "https://github.com/weaviate/Verba",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _VERBA_AVAILABLE,
        "load_error": _VERBA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_verba_available",
            "verba_memory_add",
            "verba_memory_search",
        ],
    }


__all__ = [
    "is_verba_available",
    "verba_memory_add",
    "verba_memory_search",
    "verba_get_info",
]

if _VERBA_AVAILABLE:
    _logger.info("Verba adapter configured")
else:
    _logger.debug("Verba adapter not configured")
