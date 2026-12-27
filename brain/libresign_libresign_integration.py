"""LibreSign/libresign integration for OKTIMAS.

LibreSign/libresign (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreSign/libresign

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRESIGN_LIBRESIGN_URL',)
_LIBRESIGN_LIBRESIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRESIGN_LIBRESIGN_ENDPOINT = _val
        break
_LIBRESIGN_LIBRESIGN_AVAILABLE = bool(_LIBRESIGN_LIBRESIGN_ENDPOINT)
_LIBRESIGN_LIBRESIGN_IMPORT_ERROR = None if _LIBRESIGN_LIBRESIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreSign/libresign adapter"
)


_logger = logging.getLogger("oktimas.libresign_libresign")


def is_libresign_libresign_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRESIGN_LIBRESIGN_AVAILABLE


def libresign_libresign_memory_add(text: str, namespace: str = "libresign_libresign") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreSign/libresign namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libresign_libresign_memory_search(query: str, namespace: str = "libresign_libresign", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreSign/libresign notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libresign_libresign_get_info() -> dict:
    """Return LibreSign/libresign integration info for discovery/registry."""
    return {
        "name": "LibreSign/libresign",
        "repo": "https://github.com/LibreSign/libresign",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRESIGN_LIBRESIGN_AVAILABLE,
        "load_error": _LIBRESIGN_LIBRESIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libresign_libresign_available",
            "libresign_libresign_memory_add",
            "libresign_libresign_memory_search",
        ],
    }


__all__ = [
    "is_libresign_libresign_available",
    "libresign_libresign_memory_add",
    "libresign_libresign_memory_search",
    "libresign_libresign_get_info",
]

if _LIBRESIGN_LIBRESIGN_AVAILABLE:
    _logger.info("LibreSign/libresign adapter configured")
else:
    _logger.debug("LibreSign/libresign adapter not configured")
