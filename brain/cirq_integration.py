"""Cirq integration for OKTIMAS.

Cirq (Apache-2.0) [996] — optional Python package bridge with OKTIMAS memory.
https://github.com/quantumlib/Cirq

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CIRQ_AVAILABLE = False
_CIRQ_IMPORT_ERROR = None
try:
    import cirq  # type: ignore
    _CIRQ_AVAILABLE = True
    _CIRQ_IMPORT_ERROR = None
except BaseException as exc:
    _CIRQ_AVAILABLE = False
    _CIRQ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.cirq")
_ENV_REQUIRED = ()


def is_cirq_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CIRQ_AVAILABLE


def cirq_memory_add(text: str, namespace: str = "cirq") -> str:
    """Store a note in the OKTIMAS memory layer under the Cirq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cirq_memory_search(query: str, namespace: str = "cirq", k: int = 3) -> list:
    """Search OKTIMAS memory for Cirq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cirq_get_info() -> dict:
    """Return Cirq integration info for discovery/registry."""
    info = {
        "name": "Cirq",
        "repo": "https://github.com/quantumlib/Cirq",
        "license": "Apache-2.0",
        "package": "cirq",
        "available": _CIRQ_AVAILABLE,
        "load_error": _CIRQ_IMPORT_ERROR,
        "capabilities": [
            "is_cirq_available",
            "cirq_memory_add",
            "cirq_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_cirq_available",
    "cirq_memory_add",
    "cirq_memory_search",
    "cirq_get_info",
]

if _CIRQ_AVAILABLE:
    _logger.info("Cirq integration loaded")
else:
    _logger.debug("Cirq not available - no-op bridge")
