"""Panel integration for OKTIMAS.

Panel (BSD-3-Clause) [B306] — optional Python package bridge with OKTIMAS memory.
https://github.com/holoviz/panel

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PANEL_AVAILABLE = False
_PANEL_IMPORT_ERROR = None
try:
    import panel  # type: ignore
    _PANEL_AVAILABLE = True
    _PANEL_IMPORT_ERROR = None
except Exception as exc:
    _PANEL_AVAILABLE = False
    _PANEL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.panel")
_ENV_REQUIRED = ()


def is_panel_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PANEL_AVAILABLE


def panel_memory_add(text: str, namespace: str = "panel") -> str:
    """Store a note in the OKTIMAS memory layer under the Panel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def panel_memory_search(query: str, namespace: str = "panel", k: int = 3) -> list:
    """Search OKTIMAS memory for Panel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def panel_get_info() -> dict:
    """Return Panel integration info for discovery/registry."""
    info = {
        "name": "Panel",
        "repo": "https://github.com/holoviz/panel",
        "license": "BSD-3-Clause",
        "package": "panel",
        "available": _PANEL_AVAILABLE,
        "load_error": _PANEL_IMPORT_ERROR,
        "capabilities": [
            "is_panel_available",
            "panel_memory_add",
            "panel_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_panel_available",
    "panel_memory_add",
    "panel_memory_search",
    "panel_get_info",
]

if _PANEL_AVAILABLE:
    _logger.info("Panel integration loaded")
else:
    _logger.debug("Panel not available - no-op bridge")
