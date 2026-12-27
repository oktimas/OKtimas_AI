"""DIR integration for OKTIMAS.

DIR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dir-core/dir-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DIR_URL',)
_DIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DIR_ENDPOINT = _val
        break
_DIR_AVAILABLE = bool(_DIR_ENDPOINT)
_DIR_IMPORT_ERROR = None if _DIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DIR adapter"
)


_logger = logging.getLogger("oktimas.dir")


def is_dir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DIR_AVAILABLE


def dir_memory_add(text: str, namespace: str = "dir") -> str:
    """Store a note in the OKTIMAS memory layer under the DIR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dir_memory_search(query: str, namespace: str = "dir", k: int = 3) -> list:
    """Search OKTIMAS memory for DIR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dir_get_info() -> dict:
    """Return DIR integration info for discovery/registry."""
    return {
        "name": "DIR",
        "repo": "https://github.com/dir-core/dir-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _DIR_AVAILABLE,
        "load_error": _DIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dir_available",
            "dir_memory_add",
            "dir_memory_search",
        ],
    }


__all__ = [
    "is_dir_available",
    "dir_memory_add",
    "dir_memory_search",
    "dir_get_info",
]

if _DIR_AVAILABLE:
    _logger.info("DIR adapter configured")
else:
    _logger.debug("DIR adapter not configured")
