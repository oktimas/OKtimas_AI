"""OpenContracts integration for OKTIMAS.

OpenContracts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jsv4/opencontracts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCONTRACTS_URL',)
_OPENCONTRACTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCONTRACTS_ENDPOINT = _val
        break
_OPENCONTRACTS_AVAILABLE = bool(_OPENCONTRACTS_ENDPOINT)
_OPENCONTRACTS_IMPORT_ERROR = None if _OPENCONTRACTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenContracts adapter"
)


_logger = logging.getLogger("oktimas.opencontracts")


def is_opencontracts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCONTRACTS_AVAILABLE


def opencontracts_memory_add(text: str, namespace: str = "opencontracts") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenContracts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencontracts_memory_search(query: str, namespace: str = "opencontracts", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenContracts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencontracts_get_info() -> dict:
    """Return OpenContracts integration info for discovery/registry."""
    return {
        "name": "OpenContracts",
        "repo": "https://github.com/jsv4/opencontracts",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCONTRACTS_AVAILABLE,
        "load_error": _OPENCONTRACTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencontracts_available",
            "opencontracts_memory_add",
            "opencontracts_memory_search",
        ],
    }


__all__ = [
    "is_opencontracts_available",
    "opencontracts_memory_add",
    "opencontracts_memory_search",
    "opencontracts_get_info",
]

if _OPENCONTRACTS_AVAILABLE:
    _logger.info("OpenContracts adapter configured")
else:
    _logger.debug("OpenContracts adapter not configured")
