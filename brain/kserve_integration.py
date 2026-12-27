"""KServe integration for OKTIMAS.

KServe (Apache-2.0) [B341] — optional Python package bridge with OKTIMAS memory.
https://github.com/kserve/kserve

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KSERVE_AVAILABLE = False
_KSERVE_IMPORT_ERROR = None
try:
    import kserve  # type: ignore
    _KSERVE_AVAILABLE = True
    _KSERVE_IMPORT_ERROR = None
except Exception as exc:
    _KSERVE_AVAILABLE = False
    _KSERVE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kserve")
_ENV_REQUIRED = ()


def is_kserve_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KSERVE_AVAILABLE


def kserve_memory_add(text: str, namespace: str = "kserve") -> str:
    """Store a note in the OKTIMAS memory layer under the KServe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kserve_memory_search(query: str, namespace: str = "kserve", k: int = 3) -> list:
    """Search OKTIMAS memory for KServe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kserve_get_info() -> dict:
    """Return KServe integration info for discovery/registry."""
    info = {
        "name": "KServe",
        "repo": "https://github.com/kserve/kserve",
        "license": "Apache-2.0",
        "package": "kserve",
        "available": _KSERVE_AVAILABLE,
        "load_error": _KSERVE_IMPORT_ERROR,
        "capabilities": [
            "is_kserve_available",
            "kserve_memory_add",
            "kserve_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kserve_available",
    "kserve_memory_add",
    "kserve_memory_search",
    "kserve_get_info",
]

if _KSERVE_AVAILABLE:
    _logger.info("KServe integration loaded")
else:
    _logger.debug("KServe not available - no-op bridge")
