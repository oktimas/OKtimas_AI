"""RealtimeTTS integration for OKTIMAS.

RealtimeTTS (MIT) [192] — optional Python package bridge with OKTIMAS memory.
https://github.com/KoljaB/RealtimeTTS

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_REALTIMETTS_AVAILABLE = False
_REALTIMETTS_IMPORT_ERROR = None
try:
    import RealtimeTTS  # type: ignore  # pip package: realtimetts
    _REALTIMETTS_AVAILABLE = True
    _REALTIMETTS_IMPORT_ERROR = None
except BaseException as exc:
    _REALTIMETTS_AVAILABLE = False
    _REALTIMETTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.realtimetts")
_ENV_REQUIRED = ('REALTIMETTS_URL',)


def is_realtimetts_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _REALTIMETTS_AVAILABLE


def realtimetts_memory_add(text: str, namespace: str = "realtimetts") -> str:
    """Store a note in the OKTIMAS memory layer under the RealtimeTTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def realtimetts_memory_search(query: str, namespace: str = "realtimetts", k: int = 3) -> list:
    """Search OKTIMAS memory for RealtimeTTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def realtimetts_get_info() -> dict:
    """Return RealtimeTTS integration info for discovery/registry."""
    info = {
        "name": "RealtimeTTS",
        "repo": "https://github.com/KoljaB/RealtimeTTS",
        "license": "MIT",
        "package": "realtimetts",
        "available": _REALTIMETTS_AVAILABLE,
        "load_error": _REALTIMETTS_IMPORT_ERROR,
        "capabilities": [
            "is_realtimetts_available",
            "realtimetts_memory_add",
            "realtimetts_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_realtimetts_available",
    "realtimetts_memory_add",
    "realtimetts_memory_search",
    "realtimetts_get_info",
]

if _REALTIMETTS_AVAILABLE:
    _logger.info("RealtimeTTS integration loaded")
else:
    _logger.debug("RealtimeTTS not available - no-op bridge")
