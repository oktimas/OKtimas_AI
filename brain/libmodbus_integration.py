"""libmodbus integration for OKTIMAS.

libmodbus (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stephane/libmodbus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBMODBUS_URL',)
_LIBMODBUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBMODBUS_ENDPOINT = _val
        break
_LIBMODBUS_AVAILABLE = bool(_LIBMODBUS_ENDPOINT)
_LIBMODBUS_IMPORT_ERROR = None if _LIBMODBUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the libmodbus adapter"
)


_logger = logging.getLogger("oktimas.libmodbus")


def is_libmodbus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBMODBUS_AVAILABLE


def libmodbus_memory_add(text: str, namespace: str = "libmodbus") -> str:
    """Store a note in the OKTIMAS memory layer under the libmodbus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libmodbus_memory_search(query: str, namespace: str = "libmodbus", k: int = 3) -> list:
    """Search OKTIMAS memory for libmodbus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libmodbus_get_info() -> dict:
    """Return libmodbus integration info for discovery/registry."""
    return {
        "name": "libmodbus",
        "repo": "https://github.com/stephane/libmodbus",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBMODBUS_AVAILABLE,
        "load_error": _LIBMODBUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libmodbus_available",
            "libmodbus_memory_add",
            "libmodbus_memory_search",
        ],
    }


__all__ = [
    "is_libmodbus_available",
    "libmodbus_memory_add",
    "libmodbus_memory_search",
    "libmodbus_get_info",
]

if _LIBMODBUS_AVAILABLE:
    _logger.info("libmodbus adapter configured")
else:
    _logger.debug("libmodbus adapter not configured")
