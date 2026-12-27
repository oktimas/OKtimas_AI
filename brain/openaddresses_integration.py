"""OpenAddresses integration for OKTIMAS.

OpenAddresses (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openaddresses/openaddresses

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENADDRESSES_URL',)
_OPENADDRESSES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENADDRESSES_ENDPOINT = _val
        break
_OPENADDRESSES_AVAILABLE = bool(_OPENADDRESSES_ENDPOINT)
_OPENADDRESSES_IMPORT_ERROR = None if _OPENADDRESSES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAddresses adapter"
)


_logger = logging.getLogger("oktimas.openaddresses")


def is_openaddresses_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENADDRESSES_AVAILABLE


def openaddresses_memory_add(text: str, namespace: str = "openaddresses") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAddresses namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openaddresses_memory_search(query: str, namespace: str = "openaddresses", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAddresses notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openaddresses_get_info() -> dict:
    """Return OpenAddresses integration info for discovery/registry."""
    return {
        "name": "OpenAddresses",
        "repo": "https://github.com/openaddresses/openaddresses",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENADDRESSES_AVAILABLE,
        "load_error": _OPENADDRESSES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openaddresses_available",
            "openaddresses_memory_add",
            "openaddresses_memory_search",
        ],
    }


__all__ = [
    "is_openaddresses_available",
    "openaddresses_memory_add",
    "openaddresses_memory_search",
    "openaddresses_get_info",
]

if _OPENADDRESSES_AVAILABLE:
    _logger.info("OpenAddresses adapter configured")
else:
    _logger.debug("OpenAddresses adapter not configured")
