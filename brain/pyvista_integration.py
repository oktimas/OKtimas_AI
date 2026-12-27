"""PyVista integration for OKTIMAS.

PyVista (unverified) [888] — optional Python package bridge with OKTIMAS memory.
https://github.com/pyvista/pyvista

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYVISTA_AVAILABLE = False
_PYVISTA_IMPORT_ERROR = None
try:
    import pyvista  # type: ignore
    _PYVISTA_AVAILABLE = True
    _PYVISTA_IMPORT_ERROR = None
except BaseException as exc:
    _PYVISTA_AVAILABLE = False
    _PYVISTA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyvista")
_ENV_REQUIRED = ()


def is_pyvista_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYVISTA_AVAILABLE


def pyvista_memory_add(text: str, namespace: str = "pyvista") -> str:
    """Store a note in the OKTIMAS memory layer under the PyVista namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyvista_memory_search(query: str, namespace: str = "pyvista", k: int = 3) -> list:
    """Search OKTIMAS memory for PyVista notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyvista_get_info() -> dict:
    """Return PyVista integration info for discovery/registry."""
    info = {
        "name": "PyVista",
        "repo": "https://github.com/pyvista/pyvista",
        "license": "unverified",
        "package": "pyvista",
        "available": _PYVISTA_AVAILABLE,
        "load_error": _PYVISTA_IMPORT_ERROR,
        "capabilities": [
            "is_pyvista_available",
            "pyvista_memory_add",
            "pyvista_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyvista_available",
    "pyvista_memory_add",
    "pyvista_memory_search",
    "pyvista_get_info",
]

if _PYVISTA_AVAILABLE:
    _logger.info("PyVista integration loaded")
else:
    _logger.debug("PyVista not available - no-op bridge")
