"""LibRaw/LibRaw integration for OKTIMAS.

LibRaw/LibRaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibRaw/LibRaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRAW_LIBRAW_URL',)
_LIBRAW_LIBRAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRAW_LIBRAW_ENDPOINT = _val
        break
_LIBRAW_LIBRAW_AVAILABLE = bool(_LIBRAW_LIBRAW_ENDPOINT)
_LIBRAW_LIBRAW_IMPORT_ERROR = None if _LIBRAW_LIBRAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibRaw/LibRaw adapter"
)


_logger = logging.getLogger("oktimas.libraw_libraw")


def is_libraw_libraw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRAW_LIBRAW_AVAILABLE


def libraw_libraw_memory_add(text: str, namespace: str = "libraw_libraw") -> str:
    """Store a note in the OKTIMAS memory layer under the LibRaw/LibRaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libraw_libraw_memory_search(query: str, namespace: str = "libraw_libraw", k: int = 3) -> list:
    """Search OKTIMAS memory for LibRaw/LibRaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libraw_libraw_get_info() -> dict:
    """Return LibRaw/LibRaw integration info for discovery/registry."""
    return {
        "name": "LibRaw/LibRaw",
        "repo": "https://github.com/LibRaw/LibRaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRAW_LIBRAW_AVAILABLE,
        "load_error": _LIBRAW_LIBRAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libraw_libraw_available",
            "libraw_libraw_memory_add",
            "libraw_libraw_memory_search",
        ],
    }


__all__ = [
    "is_libraw_libraw_available",
    "libraw_libraw_memory_add",
    "libraw_libraw_memory_search",
    "libraw_libraw_get_info",
]

if _LIBRAW_LIBRAW_AVAILABLE:
    _logger.info("LibRaw/LibRaw adapter configured")
else:
    _logger.debug("LibRaw/LibRaw adapter not configured")
