"""manim-community integration for OKTIMAS.

manim-community (unverified) [1319] — optional Python package bridge with OKTIMAS memory.
https://github.com/ManimCommunity/manim

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MANIM_4_AVAILABLE = False
_MANIM_4_IMPORT_ERROR = None
try:
    import manim  # type: ignore
    _MANIM_4_AVAILABLE = True
    _MANIM_4_IMPORT_ERROR = None
except BaseException as exc:
    _MANIM_4_AVAILABLE = False
    _MANIM_4_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.manim_4")
_ENV_REQUIRED = ()


def is_manim_4_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MANIM_4_AVAILABLE


def manim_4_memory_add(text: str, namespace: str = "manim_4") -> str:
    """Store a note in the OKTIMAS memory layer under the manim-community namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manim_4_memory_search(query: str, namespace: str = "manim_4", k: int = 3) -> list:
    """Search OKTIMAS memory for manim-community notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manim_4_get_info() -> dict:
    """Return manim-community integration info for discovery/registry."""
    info = {
        "name": "manim-community",
        "repo": "https://github.com/ManimCommunity/manim",
        "license": "unverified",
        "package": "manim",
        "available": _MANIM_4_AVAILABLE,
        "load_error": _MANIM_4_IMPORT_ERROR,
        "capabilities": [
            "is_manim_4_available",
            "manim_4_memory_add",
            "manim_4_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_manim_4_available",
    "manim_4_memory_add",
    "manim_4_memory_search",
    "manim_4_get_info",
]

if _MANIM_4_AVAILABLE:
    _logger.info("manim-community integration loaded")
else:
    _logger.debug("manim-community not available - no-op bridge")
