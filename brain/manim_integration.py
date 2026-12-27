"""Manim (3b1b) integration for OKTIMAS.

Manim (3b1b) (unverified) [1049] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/3b1b/manim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MANIM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANIM_ENDPOINT = _val
        break
_MANIM_AVAILABLE = bool(_MANIM_ENDPOINT)
_MANIM_IMPORT_ERROR = None if _MANIM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Manim (3b1b) adapter"
)


_logger = logging.getLogger("oktimas.manim")


def is_manim_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANIM_AVAILABLE


def manim_memory_add(text: str, namespace: str = "manim") -> str:
    """Store a note in the OKTIMAS memory layer under the Manim (3b1b) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manim_memory_search(query: str, namespace: str = "manim", k: int = 3) -> list:
    """Search OKTIMAS memory for Manim (3b1b) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manim_get_info() -> dict:
    """Return Manim (3b1b) integration info for discovery/registry."""
    return {
        "name": "Manim (3b1b)",
        "repo": "https://github.com/3b1b/manim",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANIM_AVAILABLE,
        "load_error": _MANIM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_manim_available",
            "manim_memory_add",
            "manim_memory_search",
        ],
    }


__all__ = [
    "is_manim_available",
    "manim_memory_add",
    "manim_memory_search",
    "manim_get_info",
]

if _MANIM_AVAILABLE:
    _logger.info("Manim (3b1b) adapter configured")
else:
    _logger.debug("Manim (3b1b) adapter not configured")
