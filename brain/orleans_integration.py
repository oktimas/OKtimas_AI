"""Orleans integration for OKTIMAS.

Orleans (unverified) [245] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dotnet/orleans

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORLEANS_URL',)
_ORLEANS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORLEANS_ENDPOINT = _val
        break
_ORLEANS_AVAILABLE = bool(_ORLEANS_ENDPOINT)
_ORLEANS_IMPORT_ERROR = None if _ORLEANS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Orleans adapter"
)


_logger = logging.getLogger("oktimas.orleans")


def is_orleans_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORLEANS_AVAILABLE


def orleans_memory_add(text: str, namespace: str = "orleans") -> str:
    """Store a note in the OKTIMAS memory layer under the Orleans namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orleans_memory_search(query: str, namespace: str = "orleans", k: int = 3) -> list:
    """Search OKTIMAS memory for Orleans notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orleans_get_info() -> dict:
    """Return Orleans integration info for discovery/registry."""
    return {
        "name": "Orleans",
        "repo": "https://github.com/dotnet/orleans",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORLEANS_AVAILABLE,
        "load_error": _ORLEANS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orleans_available",
            "orleans_memory_add",
            "orleans_memory_search",
        ],
    }


__all__ = [
    "is_orleans_available",
    "orleans_memory_add",
    "orleans_memory_search",
    "orleans_get_info",
]

if _ORLEANS_AVAILABLE:
    _logger.info("Orleans adapter configured")
else:
    _logger.debug("Orleans adapter not configured")
