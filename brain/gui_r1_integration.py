"""GUI-R1 integration for OKTIMAS.

GUI-R1 (unverified) [7] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ritzz-ai/GUI-R1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GUI_R1_URL',)
_GUI_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GUI_R1_ENDPOINT = _val
        break
_GUI_R1_AVAILABLE = bool(_GUI_R1_ENDPOINT)
_GUI_R1_IMPORT_ERROR = None if _GUI_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GUI-R1 adapter"
)


_logger = logging.getLogger("oktimas.gui_r1")


def is_gui_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GUI_R1_AVAILABLE


def gui_r1_memory_add(text: str, namespace: str = "gui_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the GUI-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gui_r1_memory_search(query: str, namespace: str = "gui_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for GUI-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gui_r1_get_info() -> dict:
    """Return GUI-R1 integration info for discovery/registry."""
    return {
        "name": "GUI-R1",
        "repo": "https://github.com/ritzz-ai/GUI-R1",
        "license": "unverified",
        "kind": "adapter",
        "available": _GUI_R1_AVAILABLE,
        "load_error": _GUI_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gui_r1_available",
            "gui_r1_memory_add",
            "gui_r1_memory_search",
        ],
    }


__all__ = [
    "is_gui_r1_available",
    "gui_r1_memory_add",
    "gui_r1_memory_search",
    "gui_r1_get_info",
]

if _GUI_R1_AVAILABLE:
    _logger.info("GUI-R1 adapter configured")
else:
    _logger.debug("GUI-R1 adapter not configured")
