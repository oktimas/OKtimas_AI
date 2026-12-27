"""PyTorch Lightning integration for OKTIMAS.

PyTorch Lightning (Apache-2.0) [B175] — optional Python package bridge with OKTIMAS memory.
https://github.com/Lightning-AI/pytorch-lightning

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PYTORCH_LIGHTNING_AVAILABLE = False
_PYTORCH_LIGHTNING_IMPORT_ERROR = None
try:
    import lightning  # type: ignore
    _PYTORCH_LIGHTNING_AVAILABLE = True
    _PYTORCH_LIGHTNING_IMPORT_ERROR = None
except Exception as exc:
    _PYTORCH_LIGHTNING_AVAILABLE = False
    _PYTORCH_LIGHTNING_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pytorch_lightning")
_ENV_REQUIRED = ()


def is_pytorch_lightning_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PYTORCH_LIGHTNING_AVAILABLE


def pytorch_lightning_memory_add(text: str, namespace: str = "pytorch_lightning") -> str:
    """Store a note in the OKTIMAS memory layer under the PyTorch Lightning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pytorch_lightning_memory_search(query: str, namespace: str = "pytorch_lightning", k: int = 3) -> list:
    """Search OKTIMAS memory for PyTorch Lightning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pytorch_lightning_get_info() -> dict:
    """Return PyTorch Lightning integration info for discovery/registry."""
    info = {
        "name": "PyTorch Lightning",
        "repo": "https://github.com/Lightning-AI/pytorch-lightning",
        "license": "Apache-2.0",
        "package": "lightning",
        "available": _PYTORCH_LIGHTNING_AVAILABLE,
        "load_error": _PYTORCH_LIGHTNING_IMPORT_ERROR,
        "capabilities": [
            "is_pytorch_lightning_available",
            "pytorch_lightning_memory_add",
            "pytorch_lightning_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pytorch_lightning_available",
    "pytorch_lightning_memory_add",
    "pytorch_lightning_memory_search",
    "pytorch_lightning_get_info",
]

if _PYTORCH_LIGHTNING_AVAILABLE:
    _logger.info("PyTorch Lightning integration loaded")
else:
    _logger.debug("PyTorch Lightning not available - no-op bridge")
