"""kserve integration for OKTIMAS.

kserve (Apache-2.0) [1378] — optional Python package bridge with OKTIMAS memory.
https://github.com/kserve/kserve

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KSERVE_2_AVAILABLE = False
_KSERVE_2_IMPORT_ERROR = None
try:
    import kserve  # type: ignore
    _KSERVE_2_AVAILABLE = True
    _KSERVE_2_IMPORT_ERROR = None
except BaseException as exc:
    _KSERVE_2_AVAILABLE = False
    _KSERVE_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kserve_2")
_ENV_REQUIRED = ()


def is_kserve_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KSERVE_2_AVAILABLE


def kserve_2_memory_add(text: str, namespace: str = "kserve_2") -> str:
    """Store a note in the OKTIMAS memory layer under the kserve namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kserve_2_memory_search(query: str, namespace: str = "kserve_2", k: int = 3) -> list:
    """Search OKTIMAS memory for kserve notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kserve_2_get_info() -> dict:
    """Return kserve integration info for discovery/registry."""
    info = {
        "name": "kserve",
        "repo": "https://github.com/kserve/kserve",
        "license": "Apache-2.0",
        "package": "kserve",
        "available": _KSERVE_2_AVAILABLE,
        "load_error": _KSERVE_2_IMPORT_ERROR,
        "capabilities": [
            "is_kserve_2_available",
            "kserve_2_memory_add",
            "kserve_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kserve_2_available",
    "kserve_2_memory_add",
    "kserve_2_memory_search",
    "kserve_2_get_info",
]

if _KSERVE_2_AVAILABLE:
    _logger.info("kserve integration loaded")
else:
    _logger.debug("kserve not available - no-op bridge")
