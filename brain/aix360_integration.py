"""AIX360 integration for OKTIMAS.

AIX360 (Apache-2.0) [B230] — optional Python package bridge with OKTIMAS memory.
https://github.com/Trusted-AI/AIX360

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AIX360_AVAILABLE = False
_AIX360_IMPORT_ERROR = None
try:
    import aix360  # type: ignore
    _AIX360_AVAILABLE = True
    _AIX360_IMPORT_ERROR = None
except Exception as exc:
    _AIX360_AVAILABLE = False
    _AIX360_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.aix360")
_ENV_REQUIRED = ()


def is_aix360_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AIX360_AVAILABLE


def aix360_memory_add(text: str, namespace: str = "aix360") -> str:
    """Store a note in the OKTIMAS memory layer under the AIX360 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aix360_memory_search(query: str, namespace: str = "aix360", k: int = 3) -> list:
    """Search OKTIMAS memory for AIX360 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aix360_get_info() -> dict:
    """Return AIX360 integration info for discovery/registry."""
    info = {
        "name": "AIX360",
        "repo": "https://github.com/Trusted-AI/AIX360",
        "license": "Apache-2.0",
        "package": "aix360",
        "available": _AIX360_AVAILABLE,
        "load_error": _AIX360_IMPORT_ERROR,
        "capabilities": [
            "is_aix360_available",
            "aix360_memory_add",
            "aix360_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_aix360_available",
    "aix360_memory_add",
    "aix360_memory_search",
    "aix360_get_info",
]

if _AIX360_AVAILABLE:
    _logger.info("AIX360 integration loaded")
else:
    _logger.debug("AIX360 not available - no-op bridge")
