"""librenms/librenms integration for OKTIMAS.

librenms/librenms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/librenms/librenms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRENMS_LIBRENMS_URL',)
_LIBRENMS_LIBRENMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRENMS_LIBRENMS_ENDPOINT = _val
        break
_LIBRENMS_LIBRENMS_AVAILABLE = bool(_LIBRENMS_LIBRENMS_ENDPOINT)
_LIBRENMS_LIBRENMS_IMPORT_ERROR = None if _LIBRENMS_LIBRENMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the librenms/librenms adapter"
)


_logger = logging.getLogger("oktimas.librenms_librenms")


def is_librenms_librenms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRENMS_LIBRENMS_AVAILABLE


def librenms_librenms_memory_add(text: str, namespace: str = "librenms_librenms") -> str:
    """Store a note in the OKTIMAS memory layer under the librenms/librenms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librenms_librenms_memory_search(query: str, namespace: str = "librenms_librenms", k: int = 3) -> list:
    """Search OKTIMAS memory for librenms/librenms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librenms_librenms_get_info() -> dict:
    """Return librenms/librenms integration info for discovery/registry."""
    return {
        "name": "librenms/librenms",
        "repo": "https://github.com/librenms/librenms",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRENMS_LIBRENMS_AVAILABLE,
        "load_error": _LIBRENMS_LIBRENMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librenms_librenms_available",
            "librenms_librenms_memory_add",
            "librenms_librenms_memory_search",
        ],
    }


__all__ = [
    "is_librenms_librenms_available",
    "librenms_librenms_memory_add",
    "librenms_librenms_memory_search",
    "librenms_librenms_get_info",
]

if _LIBRENMS_LIBRENMS_AVAILABLE:
    _logger.info("librenms/librenms adapter configured")
else:
    _logger.debug("librenms/librenms adapter not configured")
