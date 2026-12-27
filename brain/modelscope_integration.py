"""ModelScope integration for OKTIMAS.

ModelScope (unverified) [419] — optional Python package bridge with OKTIMAS memory.
https://github.com/modelscope/modelscope

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MODELSCOPE_AVAILABLE = False
_MODELSCOPE_IMPORT_ERROR = None
try:
    import modelscope  # type: ignore
    _MODELSCOPE_AVAILABLE = True
    _MODELSCOPE_IMPORT_ERROR = None
except BaseException as exc:
    _MODELSCOPE_AVAILABLE = False
    _MODELSCOPE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.modelscope")
_ENV_REQUIRED = ('MODELSCOPE_URL',)


def is_modelscope_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MODELSCOPE_AVAILABLE


def modelscope_memory_add(text: str, namespace: str = "modelscope") -> str:
    """Store a note in the OKTIMAS memory layer under the ModelScope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modelscope_memory_search(query: str, namespace: str = "modelscope", k: int = 3) -> list:
    """Search OKTIMAS memory for ModelScope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modelscope_get_info() -> dict:
    """Return ModelScope integration info for discovery/registry."""
    info = {
        "name": "ModelScope",
        "repo": "https://github.com/modelscope/modelscope",
        "license": "unverified",
        "package": "modelscope",
        "available": _MODELSCOPE_AVAILABLE,
        "load_error": _MODELSCOPE_IMPORT_ERROR,
        "capabilities": [
            "is_modelscope_available",
            "modelscope_memory_add",
            "modelscope_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_modelscope_available",
    "modelscope_memory_add",
    "modelscope_memory_search",
    "modelscope_get_info",
]

if _MODELSCOPE_AVAILABLE:
    _logger.info("ModelScope integration loaded")
else:
    _logger.debug("ModelScope not available - no-op bridge")
