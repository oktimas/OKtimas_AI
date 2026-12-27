"""Gemini Cookbook integration for OKTIMAS.

Gemini Cookbook (Apache-2.0) [346] — optional Python package bridge with OKTIMAS memory.
https://github.com/google-gemini/cookbook

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GEMINI_COOKBOOK_AVAILABLE = False
_GEMINI_COOKBOOK_IMPORT_ERROR = None
try:
    import google.genai  # type: ignore
    _GEMINI_COOKBOOK_AVAILABLE = True
    _GEMINI_COOKBOOK_IMPORT_ERROR = None
except Exception as exc:
    _GEMINI_COOKBOOK_AVAILABLE = False
    _GEMINI_COOKBOOK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gemini_cookbook")
_ENV_REQUIRED = ('GEMINI_API_KEY',)


def is_gemini_cookbook_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GEMINI_COOKBOOK_AVAILABLE


def gemini_cookbook_memory_add(text: str, namespace: str = "gemini_cookbook") -> str:
    """Store a note in the OKTIMAS memory layer under the Gemini Cookbook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gemini_cookbook_memory_search(query: str, namespace: str = "gemini_cookbook", k: int = 3) -> list:
    """Search OKTIMAS memory for Gemini Cookbook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gemini_cookbook_get_info() -> dict:
    """Return Gemini Cookbook integration info for discovery/registry."""
    info = {
        "name": "Gemini Cookbook",
        "repo": "https://github.com/google-gemini/cookbook",
        "license": "Apache-2.0",
        "package": "google-genai",
        "available": _GEMINI_COOKBOOK_AVAILABLE,
        "load_error": _GEMINI_COOKBOOK_IMPORT_ERROR,
        "capabilities": [
            "is_gemini_cookbook_available",
            "gemini_cookbook_memory_add",
            "gemini_cookbook_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gemini_cookbook_available",
    "gemini_cookbook_memory_add",
    "gemini_cookbook_memory_search",
    "gemini_cookbook_get_info",
]

if _GEMINI_COOKBOOK_AVAILABLE:
    _logger.info("Gemini Cookbook integration loaded")
else:
    _logger.debug("Gemini Cookbook not available - no-op bridge")
