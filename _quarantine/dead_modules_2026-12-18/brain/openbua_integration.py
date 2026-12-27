"""OpenBUA integration for OKTIMAS.

OpenBUA (unverified) [39] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AliSharjeell/OpenBUA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBUA_URL',)
_OPENBUA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBUA_ENDPOINT = _val
        break
_OPENBUA_AVAILABLE = bool(_OPENBUA_ENDPOINT)
_OPENBUA_IMPORT_ERROR = None if _OPENBUA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBUA adapter"
)


_logger = logging.getLogger("oktimas.openbua")


def is_openbua_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBUA_AVAILABLE


def openbua_memory_add(text: str, namespace: str = "openbua") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBUA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbua_memory_search(query: str, namespace: str = "openbua", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBUA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbua_get_info() -> dict:
    """Return OpenBUA integration info for discovery/registry."""
    return {
        "name": "OpenBUA",
        "repo": "https://github.com/AliSharjeell/OpenBUA",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBUA_AVAILABLE,
        "load_error": _OPENBUA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbua_available",
            "openbua_memory_add",
            "openbua_memory_search",
        ],
    }


__all__ = [
    "is_openbua_available",
    "openbua_memory_add",
    "openbua_memory_search",
    "openbua_get_info",
]

if _OPENBUA_AVAILABLE:
    _logger.info("OpenBUA adapter configured")
else:
    _logger.debug("OpenBUA adapter not configured")
