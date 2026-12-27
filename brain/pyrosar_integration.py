"""johntruckenbrodt/pyroSAR integration for OKTIMAS.

johntruckenbrodt/pyroSAR (MIT License) [1291] — optional Python package bridge with OKTIMAS memory.
https://github.com/johntruckenbrodt/pyroSAR

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYROSAR_AVAILABLE = False
_PYROSAR_IMPORT_ERROR = None
try:
    import pyrosar  # type: ignore
    _PYROSAR_AVAILABLE = True
    _PYROSAR_IMPORT_ERROR = None
except BaseException as exc:
    _PYROSAR_AVAILABLE = False
    _PYROSAR_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pyrosar")
_ENV_REQUIRED = ()


def is_pyrosar_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYROSAR_AVAILABLE


def pyrosar_memory_add(text: str, namespace: str = "pyrosar") -> str:
    """Store a note in the OKTIMAS memory layer under the johntruckenbrodt/pyroSAR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyrosar_memory_search(query: str, namespace: str = "pyrosar", k: int = 3) -> list:
    """Search OKTIMAS memory for johntruckenbrodt/pyroSAR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyrosar_get_info() -> dict:
    """Return johntruckenbrodt/pyroSAR integration info for discovery/registry."""
    info = {
        "name": "johntruckenbrodt/pyroSAR",
        "repo": "https://github.com/johntruckenbrodt/pyroSAR",
        "license": "MIT License",
        "package": "pyroSAR",
        "available": _PYROSAR_AVAILABLE,
        "load_error": _PYROSAR_IMPORT_ERROR,
        "capabilities": [
            "is_pyrosar_available",
            "pyrosar_memory_add",
            "pyrosar_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pyrosar_available",
    "pyrosar_memory_add",
    "pyrosar_memory_search",
    "pyrosar_get_info",
]

if _PYROSAR_AVAILABLE:
    _logger.info("johntruckenbrodt/pyroSAR integration loaded")
else:
    _logger.debug("johntruckenbrodt/pyroSAR not available - no-op bridge")
