"""Qiskit integration for OKTIMAS.

Qiskit (unverified) [995] — optional Python package bridge with OKTIMAS memory.
https://github.com/Qiskit/qiskit

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QISKIT_AVAILABLE = False
_QISKIT_IMPORT_ERROR = None
try:
    import qiskit  # type: ignore
    _QISKIT_AVAILABLE = True
    _QISKIT_IMPORT_ERROR = None
except BaseException as exc:
    _QISKIT_AVAILABLE = False
    _QISKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.qiskit")
_ENV_REQUIRED = ()


def is_qiskit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QISKIT_AVAILABLE


def qiskit_memory_add(text: str, namespace: str = "qiskit") -> str:
    """Store a note in the OKTIMAS memory layer under the Qiskit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qiskit_memory_search(query: str, namespace: str = "qiskit", k: int = 3) -> list:
    """Search OKTIMAS memory for Qiskit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qiskit_get_info() -> dict:
    """Return Qiskit integration info for discovery/registry."""
    info = {
        "name": "Qiskit",
        "repo": "https://github.com/Qiskit/qiskit",
        "license": "unverified",
        "package": "qiskit",
        "available": _QISKIT_AVAILABLE,
        "load_error": _QISKIT_IMPORT_ERROR,
        "capabilities": [
            "is_qiskit_available",
            "qiskit_memory_add",
            "qiskit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_qiskit_available",
    "qiskit_memory_add",
    "qiskit_memory_search",
    "qiskit_get_info",
]

if _QISKIT_AVAILABLE:
    _logger.info("Qiskit integration loaded")
else:
    _logger.debug("Qiskit not available - no-op bridge")
