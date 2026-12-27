"""nerfstudio integration for OKTIMAS.

nerfstudio (Apache 2.0) [863] — optional Python package bridge with OKTIMAS memory.
https://github.com/nerfstudio-project/nerfstudio

License: Apache 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NERFSTUDIO_AVAILABLE = False
_NERFSTUDIO_IMPORT_ERROR = None
try:
    import nerfstudio  # type: ignore
    _NERFSTUDIO_AVAILABLE = True
    _NERFSTUDIO_IMPORT_ERROR = None
except BaseException as exc:
    _NERFSTUDIO_AVAILABLE = False
    _NERFSTUDIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nerfstudio")
_ENV_REQUIRED = ()


def is_nerfstudio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NERFSTUDIO_AVAILABLE


def nerfstudio_memory_add(text: str, namespace: str = "nerfstudio") -> str:
    """Store a note in the OKTIMAS memory layer under the nerfstudio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nerfstudio_memory_search(query: str, namespace: str = "nerfstudio", k: int = 3) -> list:
    """Search OKTIMAS memory for nerfstudio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nerfstudio_get_info() -> dict:
    """Return nerfstudio integration info for discovery/registry."""
    info = {
        "name": "nerfstudio",
        "repo": "https://github.com/nerfstudio-project/nerfstudio",
        "license": "Apache 2.0",
        "package": "nerfstudio",
        "available": _NERFSTUDIO_AVAILABLE,
        "load_error": _NERFSTUDIO_IMPORT_ERROR,
        "capabilities": [
            "is_nerfstudio_available",
            "nerfstudio_memory_add",
            "nerfstudio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nerfstudio_available",
    "nerfstudio_memory_add",
    "nerfstudio_memory_search",
    "nerfstudio_get_info",
]

if _NERFSTUDIO_AVAILABLE:
    _logger.info("nerfstudio integration loaded")
else:
    _logger.debug("nerfstudio not available - no-op bridge")
