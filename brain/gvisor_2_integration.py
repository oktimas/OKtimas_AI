"""gVisor integration for OKTIMAS.

gVisor (Apache-2.0) [364] — optional Python package bridge with OKTIMAS memory.
https://github.com/gvisor/gvisor

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GVISOR_2_AVAILABLE = False
_GVISOR_2_IMPORT_ERROR = None
try:
    import gvisor  # type: ignore
    _GVISOR_2_AVAILABLE = True
    _GVISOR_2_IMPORT_ERROR = None
except BaseException as exc:
    _GVISOR_2_AVAILABLE = False
    _GVISOR_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gvisor_2")
_ENV_REQUIRED = ('GVISOR_2_URL',)


def is_gvisor_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GVISOR_2_AVAILABLE


def gvisor_2_memory_add(text: str, namespace: str = "gvisor_2") -> str:
    """Store a note in the OKTIMAS memory layer under the gVisor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gvisor_2_memory_search(query: str, namespace: str = "gvisor_2", k: int = 3) -> list:
    """Search OKTIMAS memory for gVisor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gvisor_2_get_info() -> dict:
    """Return gVisor integration info for discovery/registry."""
    info = {
        "name": "gVisor",
        "repo": "https://github.com/gvisor/gvisor",
        "license": "Apache-2.0",
        "package": "gvisor",
        "available": _GVISOR_2_AVAILABLE,
        "load_error": _GVISOR_2_IMPORT_ERROR,
        "capabilities": [
            "is_gvisor_2_available",
            "gvisor_2_memory_add",
            "gvisor_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gvisor_2_available",
    "gvisor_2_memory_add",
    "gvisor_2_memory_search",
    "gvisor_2_get_info",
]

if _GVISOR_2_AVAILABLE:
    _logger.info("gVisor integration loaded")
else:
    _logger.debug("gVisor not available - no-op bridge")
