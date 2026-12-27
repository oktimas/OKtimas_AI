"""scratch-gui integration for OKTIMAS.

scratch-gui (unverified) [1410] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/scratchfoundation/scratch-gui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SCRATCH_GUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCRATCH_GUI_ENDPOINT = _val
        break
_SCRATCH_GUI_AVAILABLE = bool(_SCRATCH_GUI_ENDPOINT)
_SCRATCH_GUI_IMPORT_ERROR = None if _SCRATCH_GUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scratch-gui adapter"
)


_logger = logging.getLogger("oktimas.scratch_gui")


def is_scratch_gui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCRATCH_GUI_AVAILABLE


def scratch_gui_memory_add(text: str, namespace: str = "scratch_gui") -> str:
    """Store a note in the OKTIMAS memory layer under the scratch-gui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scratch_gui_memory_search(query: str, namespace: str = "scratch_gui", k: int = 3) -> list:
    """Search OKTIMAS memory for scratch-gui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scratch_gui_get_info() -> dict:
    """Return scratch-gui integration info for discovery/registry."""
    return {
        "name": "scratch-gui",
        "repo": "https://github.com/scratchfoundation/scratch-gui",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCRATCH_GUI_AVAILABLE,
        "load_error": _SCRATCH_GUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scratch_gui_available",
            "scratch_gui_memory_add",
            "scratch_gui_memory_search",
        ],
    }


__all__ = [
    "is_scratch_gui_available",
    "scratch_gui_memory_add",
    "scratch_gui_memory_search",
    "scratch_gui_get_info",
]

if _SCRATCH_GUI_AVAILABLE:
    _logger.info("scratch-gui adapter configured")
else:
    _logger.debug("scratch-gui adapter not configured")
