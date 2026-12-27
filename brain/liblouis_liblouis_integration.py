"""liblouis/liblouis integration for OKTIMAS.

liblouis/liblouis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liblouis/liblouis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBLOUIS_LIBLOUIS_URL',)
_LIBLOUIS_LIBLOUIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBLOUIS_LIBLOUIS_ENDPOINT = _val
        break
_LIBLOUIS_LIBLOUIS_AVAILABLE = bool(_LIBLOUIS_LIBLOUIS_ENDPOINT)
_LIBLOUIS_LIBLOUIS_IMPORT_ERROR = None if _LIBLOUIS_LIBLOUIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the liblouis/liblouis adapter"
)


_logger = logging.getLogger("oktimas.liblouis_liblouis")


def is_liblouis_liblouis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBLOUIS_LIBLOUIS_AVAILABLE


def liblouis_liblouis_memory_add(text: str, namespace: str = "liblouis_liblouis") -> str:
    """Store a note in the OKTIMAS memory layer under the liblouis/liblouis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def liblouis_liblouis_memory_search(query: str, namespace: str = "liblouis_liblouis", k: int = 3) -> list:
    """Search OKTIMAS memory for liblouis/liblouis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def liblouis_liblouis_get_info() -> dict:
    """Return liblouis/liblouis integration info for discovery/registry."""
    return {
        "name": "liblouis/liblouis",
        "repo": "https://github.com/liblouis/liblouis",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBLOUIS_LIBLOUIS_AVAILABLE,
        "load_error": _LIBLOUIS_LIBLOUIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_liblouis_liblouis_available",
            "liblouis_liblouis_memory_add",
            "liblouis_liblouis_memory_search",
        ],
    }


__all__ = [
    "is_liblouis_liblouis_available",
    "liblouis_liblouis_memory_add",
    "liblouis_liblouis_memory_search",
    "liblouis_liblouis_get_info",
]

if _LIBLOUIS_LIBLOUIS_AVAILABLE:
    _logger.info("liblouis/liblouis adapter configured")
else:
    _logger.debug("liblouis/liblouis adapter not configured")
