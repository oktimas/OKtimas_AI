"""open-daytona integration for OKTIMAS.

open-daytona (Apache-2.0) [51] — optional Python package bridge with OKTIMAS memory.
https://github.com/andylizf/open-daytona

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPEN_DAYTONA_I_AVAILABLE = False
_OPEN_DAYTONA_I_IMPORT_ERROR = None
try:
    import open_daytona  # type: ignore
    _OPEN_DAYTONA_I_AVAILABLE = True
    _OPEN_DAYTONA_I_IMPORT_ERROR = None
except BaseException as exc:
    _OPEN_DAYTONA_I_AVAILABLE = False
    _OPEN_DAYTONA_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.open_daytona_i")
_ENV_REQUIRED = ('OPEN_DAYTONA_I_URL',)


def is_open_daytona_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPEN_DAYTONA_I_AVAILABLE


def open_daytona_i_memory_add(text: str, namespace: str = "open_daytona_i") -> str:
    """Store a note in the OKTIMAS memory layer under the open-daytona namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_daytona_i_memory_search(query: str, namespace: str = "open_daytona_i", k: int = 3) -> list:
    """Search OKTIMAS memory for open-daytona notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_daytona_i_get_info() -> dict:
    """Return open-daytona integration info for discovery/registry."""
    info = {
        "name": "open-daytona",
        "repo": "https://github.com/andylizf/open-daytona",
        "license": "Apache-2.0",
        "package": "open-daytona",
        "available": _OPEN_DAYTONA_I_AVAILABLE,
        "load_error": _OPEN_DAYTONA_I_IMPORT_ERROR,
        "capabilities": [
            "is_open_daytona_i_available",
            "open_daytona_i_memory_add",
            "open_daytona_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_open_daytona_i_available",
    "open_daytona_i_memory_add",
    "open_daytona_i_memory_search",
    "open_daytona_i_get_info",
]

if _OPEN_DAYTONA_I_AVAILABLE:
    _logger.info("open-daytona integration loaded")
else:
    _logger.debug("open-daytona not available - no-op bridge")
