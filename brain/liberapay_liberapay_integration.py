"""liberapay/liberapay integration for OKTIMAS.

liberapay/liberapay (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liberapay/liberapay

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBERAPAY_LIBERAPAY_URL',)
_LIBERAPAY_LIBERAPAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBERAPAY_LIBERAPAY_ENDPOINT = _val
        break
_LIBERAPAY_LIBERAPAY_AVAILABLE = bool(_LIBERAPAY_LIBERAPAY_ENDPOINT)
_LIBERAPAY_LIBERAPAY_IMPORT_ERROR = None if _LIBERAPAY_LIBERAPAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the liberapay/liberapay adapter"
)


_logger = logging.getLogger("oktimas.liberapay_liberapay")


def is_liberapay_liberapay_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBERAPAY_LIBERAPAY_AVAILABLE


def liberapay_liberapay_memory_add(text: str, namespace: str = "liberapay_liberapay") -> str:
    """Store a note in the OKTIMAS memory layer under the liberapay/liberapay namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def liberapay_liberapay_memory_search(query: str, namespace: str = "liberapay_liberapay", k: int = 3) -> list:
    """Search OKTIMAS memory for liberapay/liberapay notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def liberapay_liberapay_get_info() -> dict:
    """Return liberapay/liberapay integration info for discovery/registry."""
    return {
        "name": "liberapay/liberapay",
        "repo": "https://github.com/liberapay/liberapay",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBERAPAY_LIBERAPAY_AVAILABLE,
        "load_error": _LIBERAPAY_LIBERAPAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_liberapay_liberapay_available",
            "liberapay_liberapay_memory_add",
            "liberapay_liberapay_memory_search",
        ],
    }


__all__ = [
    "is_liberapay_liberapay_available",
    "liberapay_liberapay_memory_add",
    "liberapay_liberapay_memory_search",
    "liberapay_liberapay_get_info",
]

if _LIBERAPAY_LIBERAPAY_AVAILABLE:
    _logger.info("liberapay/liberapay adapter configured")
else:
    _logger.debug("liberapay/liberapay adapter not configured")
