"""TensorZero integration for OKTIMAS.

TensorZero (Apache Software License) [238] — optional Python package bridge with OKTIMAS memory.
https://github.com/tensorzero/tensorzero

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TENSORZERO_AVAILABLE = False
_TENSORZERO_IMPORT_ERROR = None
try:
    import tensorzero  # type: ignore
    _TENSORZERO_AVAILABLE = True
    _TENSORZERO_IMPORT_ERROR = None
except BaseException as exc:
    _TENSORZERO_AVAILABLE = False
    _TENSORZERO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tensorzero")
_ENV_REQUIRED = ('TENSORZERO_URL',)


def is_tensorzero_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TENSORZERO_AVAILABLE


def tensorzero_memory_add(text: str, namespace: str = "tensorzero") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorZero namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorzero_memory_search(query: str, namespace: str = "tensorzero", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorZero notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorzero_get_info() -> dict:
    """Return TensorZero integration info for discovery/registry."""
    info = {
        "name": "TensorZero",
        "repo": "https://github.com/tensorzero/tensorzero",
        "license": "Apache Software License",
        "package": "tensorzero",
        "available": _TENSORZERO_AVAILABLE,
        "load_error": _TENSORZERO_IMPORT_ERROR,
        "capabilities": [
            "is_tensorzero_available",
            "tensorzero_memory_add",
            "tensorzero_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tensorzero_available",
    "tensorzero_memory_add",
    "tensorzero_memory_search",
    "tensorzero_get_info",
]

if _TENSORZERO_AVAILABLE:
    _logger.info("TensorZero integration loaded")
else:
    _logger.debug("TensorZero not available - no-op bridge")
