"""NocoDB integration for OKTIMAS.

NocoDB (AGPL-3.0) [B292] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nocodb/nocodb

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOCODB_URL',)
_NOCODB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOCODB_ENDPOINT = _val
        break
_NOCODB_AVAILABLE = bool(_NOCODB_ENDPOINT)
_NOCODB_IMPORT_ERROR = None if _NOCODB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NocoDB adapter"
)


_logger = logging.getLogger("oktimas.nocodb")


def is_nocodb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOCODB_AVAILABLE


def nocodb_memory_add(text: str, namespace: str = "nocodb") -> str:
    """Store a note in the OKTIMAS memory layer under the NocoDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nocodb_memory_search(query: str, namespace: str = "nocodb", k: int = 3) -> list:
    """Search OKTIMAS memory for NocoDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nocodb_get_info() -> dict:
    """Return NocoDB integration info for discovery/registry."""
    return {
        "name": "NocoDB",
        "repo": "https://github.com/nocodb/nocodb",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _NOCODB_AVAILABLE,
        "load_error": _NOCODB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nocodb_available",
            "nocodb_memory_add",
            "nocodb_memory_search",
        ],
    }


__all__ = [
    "is_nocodb_available",
    "nocodb_memory_add",
    "nocodb_memory_search",
    "nocodb_get_info",
]

if _NOCODB_AVAILABLE:
    _logger.info("NocoDB adapter configured")
else:
    _logger.debug("NocoDB adapter not configured")
