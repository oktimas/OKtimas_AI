"""daytona integration for OKTIMAS.

daytona (Apache-2.0) [1475] — optional Python package bridge with OKTIMAS memory.
https://github.com/daytonaio/daytona

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DAYTONA_AVAILABLE = False
_DAYTONA_IMPORT_ERROR = None
try:
    import daytona  # type: ignore
    _DAYTONA_AVAILABLE = True
    _DAYTONA_IMPORT_ERROR = None
except BaseException as exc:
    _DAYTONA_AVAILABLE = False
    _DAYTONA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.daytona")
_ENV_REQUIRED = ()


def is_daytona_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DAYTONA_AVAILABLE


def daytona_memory_add(text: str, namespace: str = "daytona") -> str:
    """Store a note in the OKTIMAS memory layer under the daytona namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def daytona_memory_search(query: str, namespace: str = "daytona", k: int = 3) -> list:
    """Search OKTIMAS memory for daytona notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def daytona_get_info() -> dict:
    """Return daytona integration info for discovery/registry."""
    info = {
        "name": "daytona",
        "repo": "https://github.com/daytonaio/daytona",
        "license": "Apache-2.0",
        "package": "daytona",
        "available": _DAYTONA_AVAILABLE,
        "load_error": _DAYTONA_IMPORT_ERROR,
        "capabilities": [
            "is_daytona_available",
            "daytona_memory_add",
            "daytona_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_daytona_available",
    "daytona_memory_add",
    "daytona_memory_search",
    "daytona_get_info",
]

if _DAYTONA_AVAILABLE:
    _logger.info("daytona integration loaded")
else:
    _logger.debug("daytona not available - no-op bridge")
