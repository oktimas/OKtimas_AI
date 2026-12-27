"""NiceGUI integration for OKTIMAS.

NiceGUI (MIT) [B305] — optional Python package bridge with OKTIMAS memory.
https://github.com/zauberzeug/nicegui

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NICEGUI_AVAILABLE = False
_NICEGUI_IMPORT_ERROR = None
try:
    import nicegui  # type: ignore
    _NICEGUI_AVAILABLE = True
    _NICEGUI_IMPORT_ERROR = None
except Exception as exc:
    _NICEGUI_AVAILABLE = False
    _NICEGUI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nicegui")
_ENV_REQUIRED = ()


def is_nicegui_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NICEGUI_AVAILABLE


def nicegui_memory_add(text: str, namespace: str = "nicegui") -> str:
    """Store a note in the OKTIMAS memory layer under the NiceGUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nicegui_memory_search(query: str, namespace: str = "nicegui", k: int = 3) -> list:
    """Search OKTIMAS memory for NiceGUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nicegui_get_info() -> dict:
    """Return NiceGUI integration info for discovery/registry."""
    info = {
        "name": "NiceGUI",
        "repo": "https://github.com/zauberzeug/nicegui",
        "license": "MIT",
        "package": "nicegui",
        "available": _NICEGUI_AVAILABLE,
        "load_error": _NICEGUI_IMPORT_ERROR,
        "capabilities": [
            "is_nicegui_available",
            "nicegui_memory_add",
            "nicegui_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nicegui_available",
    "nicegui_memory_add",
    "nicegui_memory_search",
    "nicegui_get_info",
]

if _NICEGUI_AVAILABLE:
    _logger.info("NiceGUI integration loaded")
else:
    _logger.debug("NiceGUI not available - no-op bridge")
