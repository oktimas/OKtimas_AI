"""TorchDrug integration for OKTIMAS.

TorchDrug (Apache-2.0) [974] — optional Python package bridge with OKTIMAS memory.
https://github.com/DeepGraphLearning/torchdrug

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TORCHDRUG_AVAILABLE = False
_TORCHDRUG_IMPORT_ERROR = None
try:
    import torchdrug  # type: ignore
    _TORCHDRUG_AVAILABLE = True
    _TORCHDRUG_IMPORT_ERROR = None
except BaseException as exc:
    _TORCHDRUG_AVAILABLE = False
    _TORCHDRUG_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.torchdrug")
_ENV_REQUIRED = ()


def is_torchdrug_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TORCHDRUG_AVAILABLE


def torchdrug_memory_add(text: str, namespace: str = "torchdrug") -> str:
    """Store a note in the OKTIMAS memory layer under the TorchDrug namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def torchdrug_memory_search(query: str, namespace: str = "torchdrug", k: int = 3) -> list:
    """Search OKTIMAS memory for TorchDrug notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def torchdrug_get_info() -> dict:
    """Return TorchDrug integration info for discovery/registry."""
    info = {
        "name": "TorchDrug",
        "repo": "https://github.com/DeepGraphLearning/torchdrug",
        "license": "Apache-2.0",
        "package": "torchdrug",
        "available": _TORCHDRUG_AVAILABLE,
        "load_error": _TORCHDRUG_IMPORT_ERROR,
        "capabilities": [
            "is_torchdrug_available",
            "torchdrug_memory_add",
            "torchdrug_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_torchdrug_available",
    "torchdrug_memory_add",
    "torchdrug_memory_search",
    "torchdrug_get_info",
]

if _TORCHDRUG_AVAILABLE:
    _logger.info("TorchDrug integration loaded")
else:
    _logger.debug("TorchDrug not available - no-op bridge")
