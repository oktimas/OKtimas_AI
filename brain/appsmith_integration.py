"""Appsmith integration for OKTIMAS.

Appsmith (Apache-2.0) [B293] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/appsmithorg/appsmith

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPSMITH_URL',)
_APPSMITH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPSMITH_ENDPOINT = _val
        break
_APPSMITH_AVAILABLE = bool(_APPSMITH_ENDPOINT)
_APPSMITH_IMPORT_ERROR = None if _APPSMITH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Appsmith adapter"
)


_logger = logging.getLogger("oktimas.appsmith")


def is_appsmith_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPSMITH_AVAILABLE


def appsmith_memory_add(text: str, namespace: str = "appsmith") -> str:
    """Store a note in the OKTIMAS memory layer under the Appsmith namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appsmith_memory_search(query: str, namespace: str = "appsmith", k: int = 3) -> list:
    """Search OKTIMAS memory for Appsmith notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appsmith_get_info() -> dict:
    """Return Appsmith integration info for discovery/registry."""
    return {
        "name": "Appsmith",
        "repo": "https://github.com/appsmithorg/appsmith",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _APPSMITH_AVAILABLE,
        "load_error": _APPSMITH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_appsmith_available",
            "appsmith_memory_add",
            "appsmith_memory_search",
        ],
    }


__all__ = [
    "is_appsmith_available",
    "appsmith_memory_add",
    "appsmith_memory_search",
    "appsmith_get_info",
]

if _APPSMITH_AVAILABLE:
    _logger.info("Appsmith adapter configured")
else:
    _logger.debug("Appsmith adapter not configured")
