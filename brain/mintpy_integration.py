"""insarlab/MintPy integration for OKTIMAS.

insarlab/MintPy (unverified) [1290] — optional Python package bridge with OKTIMAS memory.
https://github.com/insarlab/MintPy

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MINTPY_AVAILABLE = False
_MINTPY_IMPORT_ERROR = None
try:
    import mintpy  # type: ignore
    _MINTPY_AVAILABLE = True
    _MINTPY_IMPORT_ERROR = None
except BaseException as exc:
    _MINTPY_AVAILABLE = False
    _MINTPY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mintpy")
_ENV_REQUIRED = ()


def is_mintpy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MINTPY_AVAILABLE


def mintpy_memory_add(text: str, namespace: str = "mintpy") -> str:
    """Store a note in the OKTIMAS memory layer under the insarlab/MintPy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mintpy_memory_search(query: str, namespace: str = "mintpy", k: int = 3) -> list:
    """Search OKTIMAS memory for insarlab/MintPy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mintpy_get_info() -> dict:
    """Return insarlab/MintPy integration info for discovery/registry."""
    info = {
        "name": "insarlab/MintPy",
        "repo": "https://github.com/insarlab/MintPy",
        "license": "unverified",
        "package": "mintpy",
        "available": _MINTPY_AVAILABLE,
        "load_error": _MINTPY_IMPORT_ERROR,
        "capabilities": [
            "is_mintpy_available",
            "mintpy_memory_add",
            "mintpy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mintpy_available",
    "mintpy_memory_add",
    "mintpy_memory_search",
    "mintpy_get_info",
]

if _MINTPY_AVAILABLE:
    _logger.info("insarlab/MintPy integration loaded")
else:
    _logger.debug("insarlab/MintPy not available - no-op bridge")
