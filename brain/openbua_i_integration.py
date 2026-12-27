"""OpenBUA integration for OKTIMAS.

OpenBUA (unverified) [39] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AliSharjeell/OpenBUA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBUA_I_URL',)
_OPENBUA_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBUA_I_ENDPOINT = _val
        break
_OPENBUA_I_AVAILABLE = bool(_OPENBUA_I_ENDPOINT)
_OPENBUA_I_IMPORT_ERROR = None if _OPENBUA_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBUA adapter"
)


_logger = logging.getLogger("oktimas.openbua_i")


def is_openbua_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBUA_I_AVAILABLE


def openbua_i_memory_add(text: str, namespace: str = "openbua_i") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBUA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbua_i_memory_search(query: str, namespace: str = "openbua_i", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBUA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbua_i_get_info() -> dict:
    """Return OpenBUA integration info for discovery/registry."""
    return {
        "name": "OpenBUA",
        "repo": "https://github.com/AliSharjeell/OpenBUA",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBUA_I_AVAILABLE,
        "load_error": _OPENBUA_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbua_i_available",
            "openbua_i_memory_add",
            "openbua_i_memory_search",
        ],
    }


__all__ = [
    "is_openbua_i_available",
    "openbua_i_memory_add",
    "openbua_i_memory_search",
    "openbua_i_get_info",
]

if _OPENBUA_I_AVAILABLE:
    _logger.info("OpenBUA adapter configured")
else:
    _logger.debug("OpenBUA adapter not configured")
