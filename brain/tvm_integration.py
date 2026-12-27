"""Apache TVM integration for OKTIMAS.

Apache TVM (Apache-2.0) [B167] — optional Python package bridge with OKTIMAS memory.
https://github.com/apache/tvm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TVM_AVAILABLE = False
_TVM_IMPORT_ERROR = None
try:
    import tvm  # type: ignore
    _TVM_AVAILABLE = True
    _TVM_IMPORT_ERROR = None
except Exception as exc:
    _TVM_AVAILABLE = False
    _TVM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tvm")
_ENV_REQUIRED = ()


def is_tvm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TVM_AVAILABLE


def tvm_memory_add(text: str, namespace: str = "tvm") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache TVM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tvm_memory_search(query: str, namespace: str = "tvm", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache TVM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tvm_get_info() -> dict:
    """Return Apache TVM integration info for discovery/registry."""
    info = {
        "name": "Apache TVM",
        "repo": "https://github.com/apache/tvm",
        "license": "Apache-2.0",
        "package": "apache-tvm",
        "available": _TVM_AVAILABLE,
        "load_error": _TVM_IMPORT_ERROR,
        "capabilities": [
            "is_tvm_available",
            "tvm_memory_add",
            "tvm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tvm_available",
    "tvm_memory_add",
    "tvm_memory_search",
    "tvm_get_info",
]

if _TVM_AVAILABLE:
    _logger.info("Apache TVM integration loaded")
else:
    _logger.debug("Apache TVM not available - no-op bridge")
