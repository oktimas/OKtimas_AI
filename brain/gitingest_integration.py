"""Gitingest integration for OKTIMAS.

Gitingest (MIT License) [466] — optional Python package bridge with OKTIMAS memory.
https://github.com/coderamp-labs/gitingest

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GITINGEST_AVAILABLE = False
_GITINGEST_IMPORT_ERROR = None
try:
    import gitingest  # type: ignore
    _GITINGEST_AVAILABLE = True
    _GITINGEST_IMPORT_ERROR = None
except BaseException as exc:
    _GITINGEST_AVAILABLE = False
    _GITINGEST_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gitingest")
_ENV_REQUIRED = ()


def is_gitingest_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GITINGEST_AVAILABLE


def gitingest_memory_add(text: str, namespace: str = "gitingest") -> str:
    """Store a note in the OKTIMAS memory layer under the Gitingest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitingest_memory_search(query: str, namespace: str = "gitingest", k: int = 3) -> list:
    """Search OKTIMAS memory for Gitingest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitingest_get_info() -> dict:
    """Return Gitingest integration info for discovery/registry."""
    info = {
        "name": "Gitingest",
        "repo": "https://github.com/coderamp-labs/gitingest",
        "license": "MIT License",
        "package": "gitingest",
        "available": _GITINGEST_AVAILABLE,
        "load_error": _GITINGEST_IMPORT_ERROR,
        "capabilities": [
            "is_gitingest_available",
            "gitingest_memory_add",
            "gitingest_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gitingest_available",
    "gitingest_memory_add",
    "gitingest_memory_search",
    "gitingest_get_info",
]

if _GITINGEST_AVAILABLE:
    _logger.info("Gitingest integration loaded")
else:
    _logger.debug("Gitingest not available - no-op bridge")
