"""evergreen-library-system/Evergreen integration for OKTIMAS.

evergreen-library-system/Evergreen (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evergreen-library-system/evergreen

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_URL',)
_EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_ENDPOINT = _val
        break
_EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_AVAILABLE = bool(_EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_ENDPOINT)
_EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_IMPORT_ERROR = None if _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the evergreen-library-system/Evergreen adapter"
)


_logger = logging.getLogger("oktimas.evergreen_library_system_evergreen")


def is_evergreen_library_system_evergreen_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_AVAILABLE


def evergreen_library_system_evergreen_memory_add(text: str, namespace: str = "evergreen_library_system_evergreen") -> str:
    """Store a note in the OKTIMAS memory layer under the evergreen-library-system/Evergreen namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evergreen_library_system_evergreen_memory_search(query: str, namespace: str = "evergreen_library_system_evergreen", k: int = 3) -> list:
    """Search OKTIMAS memory for evergreen-library-system/Evergreen notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evergreen_library_system_evergreen_get_info() -> dict:
    """Return evergreen-library-system/Evergreen integration info for discovery/registry."""
    return {
        "name": "evergreen-library-system/Evergreen",
        "repo": "https://github.com/evergreen-library-system/evergreen",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_AVAILABLE,
        "load_error": _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evergreen_library_system_evergreen_available",
            "evergreen_library_system_evergreen_memory_add",
            "evergreen_library_system_evergreen_memory_search",
        ],
    }


__all__ = [
    "is_evergreen_library_system_evergreen_available",
    "evergreen_library_system_evergreen_memory_add",
    "evergreen_library_system_evergreen_memory_search",
    "evergreen_library_system_evergreen_get_info",
]

if _EVERGREEN_LIBRARY_SYSTEM_EVERGREEN_AVAILABLE:
    _logger.info("evergreen-library-system/Evergreen adapter configured")
else:
    _logger.debug("evergreen-library-system/Evergreen adapter not configured")
