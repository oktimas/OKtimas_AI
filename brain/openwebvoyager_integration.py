"""OpenWebVoyager integration for OKTIMAS.

OpenWebVoyager (unverified) [18] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MinorJerry/OpenWebVoyager

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWEBVOYAGER_URL',)
_OPENWEBVOYAGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWEBVOYAGER_ENDPOINT = _val
        break
_OPENWEBVOYAGER_AVAILABLE = bool(_OPENWEBVOYAGER_ENDPOINT)
_OPENWEBVOYAGER_IMPORT_ERROR = None if _OPENWEBVOYAGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenWebVoyager adapter"
)


_logger = logging.getLogger("oktimas.openwebvoyager")


def is_openwebvoyager_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWEBVOYAGER_AVAILABLE


def openwebvoyager_memory_add(text: str, namespace: str = "openwebvoyager") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenWebVoyager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwebvoyager_memory_search(query: str, namespace: str = "openwebvoyager", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenWebVoyager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwebvoyager_get_info() -> dict:
    """Return OpenWebVoyager integration info for discovery/registry."""
    return {
        "name": "OpenWebVoyager",
        "repo": "https://github.com/MinorJerry/OpenWebVoyager",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWEBVOYAGER_AVAILABLE,
        "load_error": _OPENWEBVOYAGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwebvoyager_available",
            "openwebvoyager_memory_add",
            "openwebvoyager_memory_search",
        ],
    }


__all__ = [
    "is_openwebvoyager_available",
    "openwebvoyager_memory_add",
    "openwebvoyager_memory_search",
    "openwebvoyager_get_info",
]

if _OPENWEBVOYAGER_AVAILABLE:
    _logger.info("OpenWebVoyager adapter configured")
else:
    _logger.debug("OpenWebVoyager adapter not configured")
