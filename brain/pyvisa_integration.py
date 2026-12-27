"""pyvisa/pyvisa integration for OKTIMAS.

pyvisa/pyvisa (MIT License) [1266] — optional Python package bridge with OKTIMAS memory.
https://github.com/pyvisa/pyvisa

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYVISA_AVAILABLE = False
_PYVISA_IMPORT_ERROR = None
try:
    import pyvisa  # type: ignore
    _PYVISA_AVAILABLE = True
    _PYVISA_IMPORT_ERROR = None
except BaseException as exc:
    _PYVISA_AVAILABLE = False
    _PYVISA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyvisa")
_ENV_REQUIRED = ()


def is_pyvisa_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYVISA_AVAILABLE


def pyvisa_memory_add(text: str, namespace: str = "pyvisa") -> str:
    """Store a note in the OKTIMAS memory layer under the pyvisa/pyvisa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyvisa_memory_search(query: str, namespace: str = "pyvisa", k: int = 3) -> list:
    """Search OKTIMAS memory for pyvisa/pyvisa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyvisa_get_info() -> dict:
    """Return pyvisa/pyvisa integration info for discovery/registry."""
    info = {
        "name": "pyvisa/pyvisa",
        "repo": "https://github.com/pyvisa/pyvisa",
        "license": "MIT License",
        "package": "PyVISA",
        "available": _PYVISA_AVAILABLE,
        "load_error": _PYVISA_IMPORT_ERROR,
        "capabilities": [
            "is_pyvisa_available",
            "pyvisa_memory_add",
            "pyvisa_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyvisa_available",
    "pyvisa_memory_add",
    "pyvisa_memory_search",
    "pyvisa_get_info",
]

if _PYVISA_AVAILABLE:
    _logger.info("pyvisa/pyvisa integration loaded")
else:
    _logger.debug("pyvisa/pyvisa not available - no-op bridge")
