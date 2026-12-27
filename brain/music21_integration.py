"""music21 integration for OKTIMAS.

music21 (BSD License) [1416] — optional Python package bridge with OKTIMAS memory.
https://github.com/cuthbertLab/music21

License: BSD License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MUSIC21_AVAILABLE = False
_MUSIC21_IMPORT_ERROR = None
try:
    import music21  # type: ignore
    _MUSIC21_AVAILABLE = True
    _MUSIC21_IMPORT_ERROR = None
except BaseException as exc:
    _MUSIC21_AVAILABLE = False
    _MUSIC21_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.music21")
_ENV_REQUIRED = ()


def is_music21_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MUSIC21_AVAILABLE


def music21_memory_add(text: str, namespace: str = "music21") -> str:
    """Store a note in the OKTIMAS memory layer under the music21 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def music21_memory_search(query: str, namespace: str = "music21", k: int = 3) -> list:
    """Search OKTIMAS memory for music21 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def music21_get_info() -> dict:
    """Return music21 integration info for discovery/registry."""
    info = {
        "name": "music21",
        "repo": "https://github.com/cuthbertLab/music21",
        "license": "BSD License",
        "package": "music21",
        "available": _MUSIC21_AVAILABLE,
        "load_error": _MUSIC21_IMPORT_ERROR,
        "capabilities": [
            "is_music21_available",
            "music21_memory_add",
            "music21_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_music21_available",
    "music21_memory_add",
    "music21_memory_search",
    "music21_get_info",
]

if _MUSIC21_AVAILABLE:
    _logger.info("music21 integration loaded")
else:
    _logger.debug("music21 not available - no-op bridge")
