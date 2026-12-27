"""AGNTCY Directory integration for OKTIMAS.

AGNTCY Directory (unverified) [222] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agntcy/dir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGNTCY_DIRECTORY_URL',)
_AGNTCY_DIRECTORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGNTCY_DIRECTORY_ENDPOINT = _val
        break
_AGNTCY_DIRECTORY_AVAILABLE = bool(_AGNTCY_DIRECTORY_ENDPOINT)
_AGNTCY_DIRECTORY_IMPORT_ERROR = None if _AGNTCY_DIRECTORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AGNTCY Directory adapter"
)


_logger = logging.getLogger("oktimas.agntcy_directory")


def is_agntcy_directory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGNTCY_DIRECTORY_AVAILABLE


def agntcy_directory_memory_add(text: str, namespace: str = "agntcy_directory") -> str:
    """Store a note in the OKTIMAS memory layer under the AGNTCY Directory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agntcy_directory_memory_search(query: str, namespace: str = "agntcy_directory", k: int = 3) -> list:
    """Search OKTIMAS memory for AGNTCY Directory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agntcy_directory_get_info() -> dict:
    """Return AGNTCY Directory integration info for discovery/registry."""
    return {
        "name": "AGNTCY Directory",
        "repo": "https://github.com/agntcy/dir",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGNTCY_DIRECTORY_AVAILABLE,
        "load_error": _AGNTCY_DIRECTORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agntcy_directory_available",
            "agntcy_directory_memory_add",
            "agntcy_directory_memory_search",
        ],
    }


__all__ = [
    "is_agntcy_directory_available",
    "agntcy_directory_memory_add",
    "agntcy_directory_memory_search",
    "agntcy_directory_get_info",
]

if _AGNTCY_DIRECTORY_AVAILABLE:
    _logger.info("AGNTCY Directory adapter configured")
else:
    _logger.debug("AGNTCY Directory adapter not configured")
