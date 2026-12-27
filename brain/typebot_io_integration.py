"""Typebot integration for OKTIMAS.

Typebot (unverified) [738] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/baptisteArno/typebot.io

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TYPEBOT_IO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPEBOT_IO_ENDPOINT = _val
        break
_TYPEBOT_IO_AVAILABLE = bool(_TYPEBOT_IO_ENDPOINT)
_TYPEBOT_IO_IMPORT_ERROR = None if _TYPEBOT_IO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Typebot adapter"
)


_logger = logging.getLogger("oktimas.typebot_io")


def is_typebot_io_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPEBOT_IO_AVAILABLE


def typebot_io_memory_add(text: str, namespace: str = "typebot_io") -> str:
    """Store a note in the OKTIMAS memory layer under the Typebot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typebot_io_memory_search(query: str, namespace: str = "typebot_io", k: int = 3) -> list:
    """Search OKTIMAS memory for Typebot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typebot_io_get_info() -> dict:
    """Return Typebot integration info for discovery/registry."""
    return {
        "name": "Typebot",
        "repo": "https://github.com/baptisteArno/typebot.io",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPEBOT_IO_AVAILABLE,
        "load_error": _TYPEBOT_IO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typebot_io_available",
            "typebot_io_memory_add",
            "typebot_io_memory_search",
        ],
    }


__all__ = [
    "is_typebot_io_available",
    "typebot_io_memory_add",
    "typebot_io_memory_search",
    "typebot_io_get_info",
]

if _TYPEBOT_IO_AVAILABLE:
    _logger.info("Typebot adapter configured")
else:
    _logger.debug("Typebot adapter not configured")
