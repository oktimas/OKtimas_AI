"""PyTorch integration for OKTIMAS.

PyTorch (BSD-3-Clause) [B171] — optional Python package bridge with OKTIMAS memory.
https://github.com/pytorch/pytorch

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTORCH_AVAILABLE = False
_PYTORCH_IMPORT_ERROR = None
try:
    import torch  # type: ignore
    _PYTORCH_AVAILABLE = True
    _PYTORCH_IMPORT_ERROR = None
except Exception as exc:
    _PYTORCH_AVAILABLE = False
    _PYTORCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pytorch")
_ENV_REQUIRED = ()


def is_pytorch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTORCH_AVAILABLE


def pytorch_memory_add(text: str, namespace: str = "pytorch") -> str:
    """Store a note in the OKTIMAS memory layer under the PyTorch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_memory_search(query: str, namespace: str = "pytorch", k: int = 3) -> list:
    """Search OKTIMAS memory for PyTorch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_get_info() -> dict:
    """Return PyTorch integration info for discovery/registry."""
    info = {
        "name": "PyTorch",
        "repo": "https://github.com/pytorch/pytorch",
        "license": "BSD-3-Clause",
        "package": "torch",
        "available": _PYTORCH_AVAILABLE,
        "load_error": _PYTORCH_IMPORT_ERROR,
        "capabilities": [
            "is_pytorch_available",
            "pytorch_memory_add",
            "pytorch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pytorch_available",
    "pytorch_memory_add",
    "pytorch_memory_search",
    "pytorch_get_info",
]

if _PYTORCH_AVAILABLE:
    _logger.info("PyTorch integration loaded")
else:
    _logger.debug("PyTorch not available - no-op bridge")
