"""PCL integration for OKTIMAS.

PCL (BSD-3-Clause) [305] — optional Python package bridge with OKTIMAS memory.
https://github.com/PointCloudLibrary/pcl

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PCL_AVAILABLE = False
_PCL_IMPORT_ERROR = None
try:
    import pcl  # type: ignore
    _PCL_AVAILABLE = True
    _PCL_IMPORT_ERROR = None
except Exception as exc:
    _PCL_AVAILABLE = False
    _PCL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pcl")
_ENV_REQUIRED = ()


def is_pcl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PCL_AVAILABLE


def pcl_memory_add(text: str, namespace: str = "pcl") -> str:
    """Store a note in the OKTIMAS memory layer under the PCL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pcl_memory_search(query: str, namespace: str = "pcl", k: int = 3) -> list:
    """Search OKTIMAS memory for PCL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pcl_get_info() -> dict:
    """Return PCL integration info for discovery/registry."""
    info = {
        "name": "PCL",
        "repo": "https://github.com/PointCloudLibrary/pcl",
        "license": "BSD-3-Clause",
        "package": "python-pcl",
        "available": _PCL_AVAILABLE,
        "load_error": _PCL_IMPORT_ERROR,
        "capabilities": [
            "is_pcl_available",
            "pcl_memory_add",
            "pcl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pcl_available",
    "pcl_memory_add",
    "pcl_memory_search",
    "pcl_get_info",
]

if _PCL_AVAILABLE:
    _logger.info("PCL integration loaded")
else:
    _logger.debug("PCL not available - no-op bridge")
