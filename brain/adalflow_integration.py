"""AdalFlow integration for OKTIMAS.

AdalFlow (MIT) [338] — optional Python package bridge with OKTIMAS memory.
https://github.com/SylphAI-Inc/AdalFlow

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ADALFLOW_AVAILABLE = False
_ADALFLOW_IMPORT_ERROR = None
try:
    import adalflow  # type: ignore
    _ADALFLOW_AVAILABLE = True
    _ADALFLOW_IMPORT_ERROR = None
except BaseException as exc:
    _ADALFLOW_AVAILABLE = False
    _ADALFLOW_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.adalflow")
_ENV_REQUIRED = ('ADALFLOW_URL',)


def is_adalflow_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ADALFLOW_AVAILABLE


def adalflow_memory_add(text: str, namespace: str = "adalflow") -> str:
    """Store a note in the OKTIMAS memory layer under the AdalFlow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adalflow_memory_search(query: str, namespace: str = "adalflow", k: int = 3) -> list:
    """Search OKTIMAS memory for AdalFlow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adalflow_get_info() -> dict:
    """Return AdalFlow integration info for discovery/registry."""
    info = {
        "name": "AdalFlow",
        "repo": "https://github.com/SylphAI-Inc/AdalFlow",
        "license": "MIT",
        "package": "adalflow",
        "available": _ADALFLOW_AVAILABLE,
        "load_error": _ADALFLOW_IMPORT_ERROR,
        "capabilities": [
            "is_adalflow_available",
            "adalflow_memory_add",
            "adalflow_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_adalflow_available",
    "adalflow_memory_add",
    "adalflow_memory_search",
    "adalflow_get_info",
]

if _ADALFLOW_AVAILABLE:
    _logger.info("AdalFlow integration loaded")
else:
    _logger.debug("AdalFlow not available - no-op bridge")
