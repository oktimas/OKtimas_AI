"""manim-3b1b integration for OKTIMAS.

manim-3b1b (unverified) [1318] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/3b1b/manim

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MANIM_3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANIM_3_ENDPOINT = _val
        break
_MANIM_3_AVAILABLE = bool(_MANIM_3_ENDPOINT)
_MANIM_3_IMPORT_ERROR = None if _MANIM_3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the manim-3b1b adapter"
)


_logger = logging.getLogger("oktimas.manim_3")


def is_manim_3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANIM_3_AVAILABLE


def manim_3_memory_add(text: str, namespace: str = "manim_3") -> str:
    """Store a note in the OKTIMAS memory layer under the manim-3b1b namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manim_3_memory_search(query: str, namespace: str = "manim_3", k: int = 3) -> list:
    """Search OKTIMAS memory for manim-3b1b notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manim_3_get_info() -> dict:
    """Return manim-3b1b integration info for discovery/registry."""
    return {
        "name": "manim-3b1b",
        "repo": "https://github.com/3b1b/manim",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANIM_3_AVAILABLE,
        "load_error": _MANIM_3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_manim_3_available",
            "manim_3_memory_add",
            "manim_3_memory_search",
        ],
    }


__all__ = [
    "is_manim_3_available",
    "manim_3_memory_add",
    "manim_3_memory_search",
    "manim_3_get_info",
]

if _MANIM_3_AVAILABLE:
    _logger.info("manim-3b1b adapter configured")
else:
    _logger.debug("manim-3b1b adapter not configured")
