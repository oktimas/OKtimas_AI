"""OpenRefine/OpenRefine integration for OKTIMAS.

OpenRefine/OpenRefine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenRefine/OpenRefine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENREFINE_OPENREFINE_URL',)
_OPENREFINE_OPENREFINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENREFINE_OPENREFINE_ENDPOINT = _val
        break
_OPENREFINE_OPENREFINE_AVAILABLE = bool(_OPENREFINE_OPENREFINE_ENDPOINT)
_OPENREFINE_OPENREFINE_IMPORT_ERROR = None if _OPENREFINE_OPENREFINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenRefine/OpenRefine adapter"
)


_logger = logging.getLogger("oktimas.openrefine_openrefine")


def is_openrefine_openrefine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENREFINE_OPENREFINE_AVAILABLE


def openrefine_openrefine_memory_add(text: str, namespace: str = "openrefine_openrefine") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenRefine/OpenRefine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openrefine_openrefine_memory_search(query: str, namespace: str = "openrefine_openrefine", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenRefine/OpenRefine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openrefine_openrefine_get_info() -> dict:
    """Return OpenRefine/OpenRefine integration info for discovery/registry."""
    return {
        "name": "OpenRefine/OpenRefine",
        "repo": "https://github.com/OpenRefine/OpenRefine",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENREFINE_OPENREFINE_AVAILABLE,
        "load_error": _OPENREFINE_OPENREFINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openrefine_openrefine_available",
            "openrefine_openrefine_memory_add",
            "openrefine_openrefine_memory_search",
        ],
    }


__all__ = [
    "is_openrefine_openrefine_available",
    "openrefine_openrefine_memory_add",
    "openrefine_openrefine_memory_search",
    "openrefine_openrefine_get_info",
]

if _OPENREFINE_OPENREFINE_AVAILABLE:
    _logger.info("OpenRefine/OpenRefine adapter configured")
else:
    _logger.debug("OpenRefine/OpenRefine adapter not configured")
