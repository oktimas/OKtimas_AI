"""magentic-ui integration for OKTIMAS.

magentic-ui (MIT) [40] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/magentic-ui

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MAGENTIC_UI_AVAILABLE = False
_MAGENTIC_UI_IMPORT_ERROR = None
try:
    import magentic_ui  # type: ignore
    _MAGENTIC_UI_AVAILABLE = True
    _MAGENTIC_UI_IMPORT_ERROR = None
except BaseException as exc:
    _MAGENTIC_UI_AVAILABLE = False
    _MAGENTIC_UI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.magentic_ui")
_ENV_REQUIRED = ('MAGENTIC_UI_URL',)


def is_magentic_ui_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MAGENTIC_UI_AVAILABLE


def magentic_ui_memory_add(text: str, namespace: str = "magentic_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the magentic-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def magentic_ui_memory_search(query: str, namespace: str = "magentic_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for magentic-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def magentic_ui_get_info() -> dict:
    """Return magentic-ui integration info for discovery/registry."""
    info = {
        "name": "magentic-ui",
        "repo": "https://github.com/microsoft/magentic-ui",
        "license": "MIT",
        "package": "magentic_ui",
        "available": _MAGENTIC_UI_AVAILABLE,
        "load_error": _MAGENTIC_UI_IMPORT_ERROR,
        "capabilities": [
            "is_magentic_ui_available",
            "magentic_ui_memory_add",
            "magentic_ui_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_magentic_ui_available",
    "magentic_ui_memory_add",
    "magentic_ui_memory_search",
    "magentic_ui_get_info",
]

if _MAGENTIC_UI_AVAILABLE:
    _logger.info("magentic-ui integration loaded")
else:
    _logger.debug("magentic-ui not available - no-op bridge")
