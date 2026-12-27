"""BEEP integration for OKTIMAS.

BEEP (Apache-2.0) [829] — optional Python package bridge with OKTIMAS memory.
https://github.com/TRI-AMDD/beep

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BEEP_AVAILABLE = False
_BEEP_IMPORT_ERROR = None
try:
    import beep  # type: ignore
    _BEEP_AVAILABLE = True
    _BEEP_IMPORT_ERROR = None
except BaseException as exc:
    _BEEP_AVAILABLE = False
    _BEEP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.beep")
_ENV_REQUIRED = ()


def is_beep_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BEEP_AVAILABLE


def beep_memory_add(text: str, namespace: str = "beep") -> str:
    """Store a note in the OKTIMAS memory layer under the BEEP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beep_memory_search(query: str, namespace: str = "beep", k: int = 3) -> list:
    """Search OKTIMAS memory for BEEP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def beep_get_info() -> dict:
    """Return BEEP integration info for discovery/registry."""
    info = {
        "name": "BEEP",
        "repo": "https://github.com/TRI-AMDD/beep",
        "license": "Apache-2.0",
        "package": "beep",
        "available": _BEEP_AVAILABLE,
        "load_error": _BEEP_IMPORT_ERROR,
        "capabilities": [
            "is_beep_available",
            "beep_memory_add",
            "beep_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_beep_available",
    "beep_memory_add",
    "beep_memory_search",
    "beep_get_info",
]

if _BEEP_AVAILABLE:
    _logger.info("BEEP integration loaded")
else:
    _logger.debug("BEEP not available - no-op bridge")
