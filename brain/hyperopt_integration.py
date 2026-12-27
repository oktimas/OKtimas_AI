"""Hyperopt integration for OKTIMAS.

Hyperopt (BSD-3-Clause) [B326] — optional Python package bridge with OKTIMAS memory.
https://github.com/hyperopt/hyperopt

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HYPEROPT_AVAILABLE = False
_HYPEROPT_IMPORT_ERROR = None
try:
    import hyperopt  # type: ignore
    _HYPEROPT_AVAILABLE = True
    _HYPEROPT_IMPORT_ERROR = None
except Exception as exc:
    _HYPEROPT_AVAILABLE = False
    _HYPEROPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.hyperopt")
_ENV_REQUIRED = ()


def is_hyperopt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HYPEROPT_AVAILABLE


def hyperopt_memory_add(text: str, namespace: str = "hyperopt") -> str:
    """Store a note in the OKTIMAS memory layer under the Hyperopt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hyperopt_memory_search(query: str, namespace: str = "hyperopt", k: int = 3) -> list:
    """Search OKTIMAS memory for Hyperopt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hyperopt_get_info() -> dict:
    """Return Hyperopt integration info for discovery/registry."""
    info = {
        "name": "Hyperopt",
        "repo": "https://github.com/hyperopt/hyperopt",
        "license": "BSD-3-Clause",
        "package": "hyperopt",
        "available": _HYPEROPT_AVAILABLE,
        "load_error": _HYPEROPT_IMPORT_ERROR,
        "capabilities": [
            "is_hyperopt_available",
            "hyperopt_memory_add",
            "hyperopt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_hyperopt_available",
    "hyperopt_memory_add",
    "hyperopt_memory_search",
    "hyperopt_get_info",
]

if _HYPEROPT_AVAILABLE:
    _logger.info("Hyperopt integration loaded")
else:
    _logger.debug("Hyperopt not available - no-op bridge")
