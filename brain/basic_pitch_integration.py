"""basic-pitch integration for OKTIMAS.

basic-pitch (unverified) [1417] — optional Python package bridge with OKTIMAS memory.
https://github.com/spotify/basic-pitch

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BASIC_PITCH_AVAILABLE = False
_BASIC_PITCH_IMPORT_ERROR = None
try:
    import basic_pitch  # type: ignore
    _BASIC_PITCH_AVAILABLE = True
    _BASIC_PITCH_IMPORT_ERROR = None
except BaseException as exc:
    _BASIC_PITCH_AVAILABLE = False
    _BASIC_PITCH_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.basic_pitch")
_ENV_REQUIRED = ()


def is_basic_pitch_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BASIC_PITCH_AVAILABLE


def basic_pitch_memory_add(text: str, namespace: str = "basic_pitch") -> str:
    """Store a note in the OKTIMAS memory layer under the basic-pitch namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def basic_pitch_memory_search(query: str, namespace: str = "basic_pitch", k: int = 3) -> list:
    """Search OKTIMAS memory for basic-pitch notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def basic_pitch_get_info() -> dict:
    """Return basic-pitch integration info for discovery/registry."""
    info = {
        "name": "basic-pitch",
        "repo": "https://github.com/spotify/basic-pitch",
        "license": "unverified",
        "package": "basic-pitch",
        "available": _BASIC_PITCH_AVAILABLE,
        "load_error": _BASIC_PITCH_IMPORT_ERROR,
        "capabilities": [
            "is_basic_pitch_available",
            "basic_pitch_memory_add",
            "basic_pitch_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_basic_pitch_available",
    "basic_pitch_memory_add",
    "basic_pitch_memory_search",
    "basic_pitch_get_info",
]

if _BASIC_PITCH_AVAILABLE:
    _logger.info("basic-pitch integration loaded")
else:
    _logger.debug("basic-pitch not available - no-op bridge")
