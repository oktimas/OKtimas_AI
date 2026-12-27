"""Kornia integration for OKTIMAS.

Kornia (Apache-2.0) [160] — optional Python package bridge with OKTIMAS memory.
https://github.com/kornia/kornia

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KORNIA_AVAILABLE = False
_KORNIA_IMPORT_ERROR = None
try:
    import kornia  # type: ignore
    _KORNIA_AVAILABLE = True
    _KORNIA_IMPORT_ERROR = None
except BaseException as exc:
    _KORNIA_AVAILABLE = False
    _KORNIA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kornia")
_ENV_REQUIRED = ('KORNIA_URL',)


def is_kornia_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KORNIA_AVAILABLE


def kornia_memory_add(text: str, namespace: str = "kornia") -> str:
    """Store a note in the OKTIMAS memory layer under the Kornia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kornia_memory_search(query: str, namespace: str = "kornia", k: int = 3) -> list:
    """Search OKTIMAS memory for Kornia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kornia_get_info() -> dict:
    """Return Kornia integration info for discovery/registry."""
    info = {
        "name": "Kornia",
        "repo": "https://github.com/kornia/kornia",
        "license": "Apache-2.0",
        "package": "kornia",
        "available": _KORNIA_AVAILABLE,
        "load_error": _KORNIA_IMPORT_ERROR,
        "capabilities": [
            "is_kornia_available",
            "kornia_memory_add",
            "kornia_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kornia_available",
    "kornia_memory_add",
    "kornia_memory_search",
    "kornia_get_info",
]

if _KORNIA_AVAILABLE:
    _logger.info("Kornia integration loaded")
else:
    _logger.debug("Kornia not available - no-op bridge")
