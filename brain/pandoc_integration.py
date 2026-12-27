"""Pandoc integration for OKTIMAS.

Pandoc (MIT License) [675] — optional Python package bridge with OKTIMAS memory.
https://github.com/jgm/pandoc

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANDOC_AVAILABLE = False
_PANDOC_IMPORT_ERROR = None
try:
    import pypandoc  # type: ignore
    _PANDOC_AVAILABLE = True
    _PANDOC_IMPORT_ERROR = None
except BaseException as exc:
    _PANDOC_AVAILABLE = False
    _PANDOC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pandoc")
_ENV_REQUIRED = ()


def is_pandoc_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANDOC_AVAILABLE


def pandoc_memory_add(text: str, namespace: str = "pandoc") -> str:
    """Store a note in the OKTIMAS memory layer under the Pandoc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pandoc_memory_search(query: str, namespace: str = "pandoc", k: int = 3) -> list:
    """Search OKTIMAS memory for Pandoc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pandoc_get_info() -> dict:
    """Return Pandoc integration info for discovery/registry."""
    info = {
        "name": "Pandoc",
        "repo": "https://github.com/jgm/pandoc",
        "license": "MIT License",
        "package": "pypandoc",
        "available": _PANDOC_AVAILABLE,
        "load_error": _PANDOC_IMPORT_ERROR,
        "capabilities": [
            "is_pandoc_available",
            "pandoc_memory_add",
            "pandoc_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pandoc_available",
    "pandoc_memory_add",
    "pandoc_memory_search",
    "pandoc_get_info",
]

if _PANDOC_AVAILABLE:
    _logger.info("Pandoc integration loaded")
else:
    _logger.debug("Pandoc not available - no-op bridge")
