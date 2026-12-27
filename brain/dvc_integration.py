"""DVC integration for OKTIMAS.

DVC (Apache-2.0) [B331] — optional Python package bridge with OKTIMAS memory.
https://github.com/iterative/dvc

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DVC_AVAILABLE = False
_DVC_IMPORT_ERROR = None
try:
    import dvc  # type: ignore
    _DVC_AVAILABLE = True
    _DVC_IMPORT_ERROR = None
except Exception as exc:
    _DVC_AVAILABLE = False
    _DVC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dvc")
_ENV_REQUIRED = ()


def is_dvc_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DVC_AVAILABLE


def dvc_memory_add(text: str, namespace: str = "dvc") -> str:
    """Store a note in the OKTIMAS memory layer under the DVC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dvc_memory_search(query: str, namespace: str = "dvc", k: int = 3) -> list:
    """Search OKTIMAS memory for DVC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dvc_get_info() -> dict:
    """Return DVC integration info for discovery/registry."""
    info = {
        "name": "DVC",
        "repo": "https://github.com/iterative/dvc",
        "license": "Apache-2.0",
        "package": "dvc",
        "available": _DVC_AVAILABLE,
        "load_error": _DVC_IMPORT_ERROR,
        "capabilities": [
            "is_dvc_available",
            "dvc_memory_add",
            "dvc_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dvc_available",
    "dvc_memory_add",
    "dvc_memory_search",
    "dvc_get_info",
]

if _DVC_AVAILABLE:
    _logger.info("DVC integration loaded")
else:
    _logger.debug("DVC not available - no-op bridge")
