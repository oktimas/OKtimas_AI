"""ExecuTorch integration for OKTIMAS.

ExecuTorch (BSD-3-Clause) [B170] — optional Python package bridge with OKTIMAS memory.
https://github.com/pytorch/executorch

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_EXECUTORCH_AVAILABLE = False
_EXECUTORCH_IMPORT_ERROR = None
try:
    import executorch  # type: ignore
    _EXECUTORCH_AVAILABLE = True
    _EXECUTORCH_IMPORT_ERROR = None
except Exception as exc:
    _EXECUTORCH_AVAILABLE = False
    _EXECUTORCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.executorch")
_ENV_REQUIRED = ()


def is_executorch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _EXECUTORCH_AVAILABLE


def executorch_memory_add(text: str, namespace: str = "executorch") -> str:
    """Store a note in the OKTIMAS memory layer under the ExecuTorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def executorch_memory_search(query: str, namespace: str = "executorch", k: int = 3) -> list:
    """Search OKTIMAS memory for ExecuTorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def executorch_get_info() -> dict:
    """Return ExecuTorch integration info for discovery/registry."""
    info = {
        "name": "ExecuTorch",
        "repo": "https://github.com/pytorch/executorch",
        "license": "BSD-3-Clause",
        "package": "executorch",
        "available": _EXECUTORCH_AVAILABLE,
        "load_error": _EXECUTORCH_IMPORT_ERROR,
        "capabilities": [
            "is_executorch_available",
            "executorch_memory_add",
            "executorch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_executorch_available",
    "executorch_memory_add",
    "executorch_memory_search",
    "executorch_get_info",
]

if _EXECUTORCH_AVAILABLE:
    _logger.info("ExecuTorch integration loaded")
else:
    _logger.debug("ExecuTorch not available - no-op bridge")
