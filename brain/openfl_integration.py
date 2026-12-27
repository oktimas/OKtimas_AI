"""OpenFL integration for OKTIMAS.

OpenFL (Apache Software License) [406] — optional Python package bridge with OKTIMAS memory.
https://github.com/securefederatedai/openfederatedlearning

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENFL_AVAILABLE = False
_OPENFL_IMPORT_ERROR = None
try:
    import openfl  # type: ignore
    _OPENFL_AVAILABLE = True
    _OPENFL_IMPORT_ERROR = None
except BaseException as exc:
    _OPENFL_AVAILABLE = False
    _OPENFL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openfl")
_ENV_REQUIRED = ('OPENFL_URL',)


def is_openfl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENFL_AVAILABLE


def openfl_memory_add(text: str, namespace: str = "openfl") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfl_memory_search(query: str, namespace: str = "openfl", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfl_get_info() -> dict:
    """Return OpenFL integration info for discovery/registry."""
    info = {
        "name": "OpenFL",
        "repo": "https://github.com/securefederatedai/openfederatedlearning",
        "license": "Apache Software License",
        "package": "openfl",
        "available": _OPENFL_AVAILABLE,
        "load_error": _OPENFL_IMPORT_ERROR,
        "capabilities": [
            "is_openfl_available",
            "openfl_memory_add",
            "openfl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openfl_available",
    "openfl_memory_add",
    "openfl_memory_search",
    "openfl_get_info",
]

if _OPENFL_AVAILABLE:
    _logger.info("OpenFL integration loaded")
else:
    _logger.debug("OpenFL not available - no-op bridge")
