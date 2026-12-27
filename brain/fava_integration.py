"""Fava integration for OKTIMAS.

Fava (unverified) [579] — optional Python package bridge with OKTIMAS memory.
https://github.com/beancount/fava

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FAVA_AVAILABLE = False
_FAVA_IMPORT_ERROR = None
try:
    import fava  # type: ignore
    _FAVA_AVAILABLE = True
    _FAVA_IMPORT_ERROR = None
except BaseException as exc:
    _FAVA_AVAILABLE = False
    _FAVA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fava")
_ENV_REQUIRED = ()


def is_fava_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FAVA_AVAILABLE


def fava_memory_add(text: str, namespace: str = "fava") -> str:
    """Store a note in the OKTIMAS memory layer under the Fava namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fava_memory_search(query: str, namespace: str = "fava", k: int = 3) -> list:
    """Search OKTIMAS memory for Fava notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fava_get_info() -> dict:
    """Return Fava integration info for discovery/registry."""
    info = {
        "name": "Fava",
        "repo": "https://github.com/beancount/fava",
        "license": "unverified",
        "package": "fava",
        "available": _FAVA_AVAILABLE,
        "load_error": _FAVA_IMPORT_ERROR,
        "capabilities": [
            "is_fava_available",
            "fava_memory_add",
            "fava_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fava_available",
    "fava_memory_add",
    "fava_memory_search",
    "fava_get_info",
]

if _FAVA_AVAILABLE:
    _logger.info("Fava integration loaded")
else:
    _logger.debug("Fava not available - no-op bridge")
