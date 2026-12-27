"""LibreCAD integration for OKTIMAS.

LibreCAD (unverified) [876] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreCAD/LibreCAD

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LIBRECAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRECAD_ENDPOINT = _val
        break
_LIBRECAD_AVAILABLE = bool(_LIBRECAD_ENDPOINT)
_LIBRECAD_IMPORT_ERROR = None if _LIBRECAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreCAD adapter"
)


_logger = logging.getLogger("oktimas.librecad")


def is_librecad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRECAD_AVAILABLE


def librecad_memory_add(text: str, namespace: str = "librecad") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreCAD namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librecad_memory_search(query: str, namespace: str = "librecad", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreCAD notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librecad_get_info() -> dict:
    """Return LibreCAD integration info for discovery/registry."""
    return {
        "name": "LibreCAD",
        "repo": "https://github.com/LibreCAD/LibreCAD",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRECAD_AVAILABLE,
        "load_error": _LIBRECAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librecad_available",
            "librecad_memory_add",
            "librecad_memory_search",
        ],
    }


__all__ = [
    "is_librecad_available",
    "librecad_memory_add",
    "librecad_memory_search",
    "librecad_get_info",
]

if _LIBRECAD_AVAILABLE:
    _logger.info("LibreCAD adapter configured")
else:
    _logger.debug("LibreCAD adapter not configured")
