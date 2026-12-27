"""devbisme/skidl integration for OKTIMAS.

devbisme/skidl (unverified) [1264] — optional Python package bridge with OKTIMAS memory.
https://github.com/devbisme/skidl

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SKIDL_AVAILABLE = False
_SKIDL_IMPORT_ERROR = None
try:
    import skidl  # type: ignore
    _SKIDL_AVAILABLE = True
    _SKIDL_IMPORT_ERROR = None
except BaseException as exc:
    _SKIDL_AVAILABLE = False
    _SKIDL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.skidl")
_ENV_REQUIRED = ()


def is_skidl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SKIDL_AVAILABLE


def skidl_memory_add(text: str, namespace: str = "skidl") -> str:
    """Store a note in the OKTIMAS memory layer under the devbisme/skidl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skidl_memory_search(query: str, namespace: str = "skidl", k: int = 3) -> list:
    """Search OKTIMAS memory for devbisme/skidl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skidl_get_info() -> dict:
    """Return devbisme/skidl integration info for discovery/registry."""
    info = {
        "name": "devbisme/skidl",
        "repo": "https://github.com/devbisme/skidl",
        "license": "unverified",
        "package": "skidl",
        "available": _SKIDL_AVAILABLE,
        "load_error": _SKIDL_IMPORT_ERROR,
        "capabilities": [
            "is_skidl_available",
            "skidl_memory_add",
            "skidl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_skidl_available",
    "skidl_memory_add",
    "skidl_memory_search",
    "skidl_get_info",
]

if _SKIDL_AVAILABLE:
    _logger.info("devbisme/skidl integration loaded")
else:
    _logger.debug("devbisme/skidl not available - no-op bridge")
