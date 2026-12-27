"""OpenBCI_GUI integration for OKTIMAS.

OpenBCI_GUI (license MIT) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenBCI/OpenBCI_GUI

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBCI_GUI_URL',)
_OPENBCI_GUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBCI_GUI_ENDPOINT = _val
        break
_OPENBCI_GUI_AVAILABLE = bool(_OPENBCI_GUI_ENDPOINT)
_OPENBCI_GUI_IMPORT_ERROR = None if _OPENBCI_GUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBCI_GUI adapter"
)


_logger = logging.getLogger("oktimas.openbci_gui")


def is_openbci_gui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBCI_GUI_AVAILABLE


def openbci_gui_memory_add(text: str, namespace: str = "openbci_gui") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBCI_GUI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbci_gui_memory_search(query: str, namespace: str = "openbci_gui", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBCI_GUI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbci_gui_get_info() -> dict:
    """Return OpenBCI_GUI integration info for discovery/registry."""
    return {
        "name": "OpenBCI_GUI",
        "repo": "https://github.com/OpenBCI/OpenBCI_GUI",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBCI_GUI_AVAILABLE,
        "load_error": _OPENBCI_GUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbci_gui_available",
            "openbci_gui_memory_add",
            "openbci_gui_memory_search",
        ],
    }


__all__ = [
    "is_openbci_gui_available",
    "openbci_gui_memory_add",
    "openbci_gui_memory_search",
    "openbci_gui_get_info",
]

if _OPENBCI_GUI_AVAILABLE:
    _logger.info("OpenBCI_GUI adapter configured")
else:
    _logger.debug("OpenBCI_GUI adapter not configured")
