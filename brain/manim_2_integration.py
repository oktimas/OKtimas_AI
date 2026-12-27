"""Manim Community integration for OKTIMAS.

Manim Community (unverified) [1050] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ManimCommunity/manim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MANIM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANIM_2_ENDPOINT = _val
        break
_MANIM_2_AVAILABLE = bool(_MANIM_2_ENDPOINT)
_MANIM_2_IMPORT_ERROR = None if _MANIM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Manim Community adapter"
)


_logger = logging.getLogger("oktimas.manim_2")


def is_manim_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANIM_2_AVAILABLE


def manim_2_memory_add(text: str, namespace: str = "manim_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Manim Community namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manim_2_memory_search(query: str, namespace: str = "manim_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Manim Community notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manim_2_get_info() -> dict:
    """Return Manim Community integration info for discovery/registry."""
    return {
        "name": "Manim Community",
        "repo": "https://github.com/ManimCommunity/manim",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANIM_2_AVAILABLE,
        "load_error": _MANIM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_manim_2_available",
            "manim_2_memory_add",
            "manim_2_memory_search",
        ],
    }


__all__ = [
    "is_manim_2_available",
    "manim_2_memory_add",
    "manim_2_memory_search",
    "manim_2_get_info",
]

if _MANIM_2_AVAILABLE:
    _logger.info("Manim Community adapter configured")
else:
    _logger.debug("Manim Community adapter not configured")
