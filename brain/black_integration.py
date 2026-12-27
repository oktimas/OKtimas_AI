"""Black integration for OKTIMAS.

Black (unverified) [483] — optional Python package bridge with OKTIMAS memory.
https://github.com/psf/black

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BLACK_AVAILABLE = False
_BLACK_IMPORT_ERROR = None
try:
    import black  # type: ignore
    _BLACK_AVAILABLE = True
    _BLACK_IMPORT_ERROR = None
except BaseException as exc:
    _BLACK_AVAILABLE = False
    _BLACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.black")
_ENV_REQUIRED = ()


def is_black_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BLACK_AVAILABLE


def black_memory_add(text: str, namespace: str = "black") -> str:
    """Store a note in the OKTIMAS memory layer under the Black namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def black_memory_search(query: str, namespace: str = "black", k: int = 3) -> list:
    """Search OKTIMAS memory for Black notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def black_get_info() -> dict:
    """Return Black integration info for discovery/registry."""
    info = {
        "name": "Black",
        "repo": "https://github.com/psf/black",
        "license": "unverified",
        "package": "black",
        "available": _BLACK_AVAILABLE,
        "load_error": _BLACK_IMPORT_ERROR,
        "capabilities": [
            "is_black_available",
            "black_memory_add",
            "black_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_black_available",
    "black_memory_add",
    "black_memory_search",
    "black_get_info",
]

if _BLACK_AVAILABLE:
    _logger.info("Black integration loaded")
else:
    _logger.debug("Black not available - no-op bridge")
