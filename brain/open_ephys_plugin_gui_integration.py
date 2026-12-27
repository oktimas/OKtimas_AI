"""open-ephys/plugin-GUI integration for OKTIMAS.

open-ephys/plugin-GUI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-ephys/plugin-gui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_EPHYS_PLUGIN_GUI_URL',)
_OPEN_EPHYS_PLUGIN_GUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_EPHYS_PLUGIN_GUI_ENDPOINT = _val
        break
_OPEN_EPHYS_PLUGIN_GUI_AVAILABLE = bool(_OPEN_EPHYS_PLUGIN_GUI_ENDPOINT)
_OPEN_EPHYS_PLUGIN_GUI_IMPORT_ERROR = None if _OPEN_EPHYS_PLUGIN_GUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-ephys/plugin-GUI adapter"
)


_logger = logging.getLogger("oktimas.open_ephys_plugin_gui")


def is_open_ephys_plugin_gui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_EPHYS_PLUGIN_GUI_AVAILABLE


def open_ephys_plugin_gui_memory_add(text: str, namespace: str = "open_ephys_plugin_gui") -> str:
    """Store a note in the OKTIMAS memory layer under the open-ephys/plugin-GUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_ephys_plugin_gui_memory_search(query: str, namespace: str = "open_ephys_plugin_gui", k: int = 3) -> list:
    """Search OKTIMAS memory for open-ephys/plugin-GUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_ephys_plugin_gui_get_info() -> dict:
    """Return open-ephys/plugin-GUI integration info for discovery/registry."""
    return {
        "name": "open-ephys/plugin-GUI",
        "repo": "https://github.com/open-ephys/plugin-gui",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_EPHYS_PLUGIN_GUI_AVAILABLE,
        "load_error": _OPEN_EPHYS_PLUGIN_GUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_ephys_plugin_gui_available",
            "open_ephys_plugin_gui_memory_add",
            "open_ephys_plugin_gui_memory_search",
        ],
    }


__all__ = [
    "is_open_ephys_plugin_gui_available",
    "open_ephys_plugin_gui_memory_add",
    "open_ephys_plugin_gui_memory_search",
    "open_ephys_plugin_gui_get_info",
]

if _OPEN_EPHYS_PLUGIN_GUI_AVAILABLE:
    _logger.info("open-ephys/plugin-GUI adapter configured")
else:
    _logger.debug("open-ephys/plugin-GUI adapter not configured")
