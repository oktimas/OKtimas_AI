"""OpenSpec integration for OKTIMAS.

OpenSpec (MIT) [622] — optional Python package bridge with OKTIMAS memory.
https://github.com/Fission-AI/OpenSpec

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENSPEC_AVAILABLE = False
_OPENSPEC_IMPORT_ERROR = None
try:
    import openspec  # type: ignore
    _OPENSPEC_AVAILABLE = True
    _OPENSPEC_IMPORT_ERROR = None
except BaseException as exc:
    _OPENSPEC_AVAILABLE = False
    _OPENSPEC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openspec")
_ENV_REQUIRED = ('OPENSPEC_URL',)


def is_openspec_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENSPEC_AVAILABLE


def openspec_memory_add(text: str, namespace: str = "openspec") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSpec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openspec_memory_search(query: str, namespace: str = "openspec", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSpec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openspec_get_info() -> dict:
    """Return OpenSpec integration info for discovery/registry."""
    info = {
        "name": "OpenSpec",
        "repo": "https://github.com/Fission-AI/OpenSpec",
        "license": "MIT",
        "package": "openspec",
        "available": _OPENSPEC_AVAILABLE,
        "load_error": _OPENSPEC_IMPORT_ERROR,
        "capabilities": [
            "is_openspec_available",
            "openspec_memory_add",
            "openspec_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openspec_available",
    "openspec_memory_add",
    "openspec_memory_search",
    "openspec_get_info",
]

if _OPENSPEC_AVAILABLE:
    _logger.info("OpenSpec integration loaded")
else:
    _logger.debug("OpenSpec not available - no-op bridge")
