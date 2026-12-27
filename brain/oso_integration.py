"""oso integration for OKTIMAS.

oso (Apache Software License) [1453] — optional Python package bridge with OKTIMAS memory.
https://github.com/osohq/oso

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OSO_AVAILABLE = False
_OSO_IMPORT_ERROR = None
try:
    import oso  # type: ignore
    _OSO_AVAILABLE = True
    _OSO_IMPORT_ERROR = None
except BaseException as exc:
    _OSO_AVAILABLE = False
    _OSO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.oso")
_ENV_REQUIRED = ()


def is_oso_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OSO_AVAILABLE


def oso_memory_add(text: str, namespace: str = "oso") -> str:
    """Store a note in the OKTIMAS memory layer under the oso namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oso_memory_search(query: str, namespace: str = "oso", k: int = 3) -> list:
    """Search OKTIMAS memory for oso notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oso_get_info() -> dict:
    """Return oso integration info for discovery/registry."""
    info = {
        "name": "oso",
        "repo": "https://github.com/osohq/oso",
        "license": "Apache Software License",
        "package": "oso",
        "available": _OSO_AVAILABLE,
        "load_error": _OSO_IMPORT_ERROR,
        "capabilities": [
            "is_oso_available",
            "oso_memory_add",
            "oso_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_oso_available",
    "oso_memory_add",
    "oso_memory_search",
    "oso_get_info",
]

if _OSO_AVAILABLE:
    _logger.info("oso integration loaded")
else:
    _logger.debug("oso not available - no-op bridge")
