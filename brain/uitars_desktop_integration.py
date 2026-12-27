"""UI-TARS Desktop integration for OKTIMAS.

UI-TARS Desktop (Apache-2.0) [B66] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/UI-TARS-desktop

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UITARS_DESKTOP_DIR',)
_UITARS_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UITARS_DESKTOP_ENDPOINT = _val
        break
_UITARS_DESKTOP_AVAILABLE = bool(_UITARS_DESKTOP_ENDPOINT)
_UITARS_DESKTOP_IMPORT_ERROR = None if _UITARS_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UI-TARS Desktop adapter"
)


_logger = logging.getLogger("oktimas.uitars_desktop")


def is_uitars_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UITARS_DESKTOP_AVAILABLE


def uitars_desktop_memory_add(text: str, namespace: str = "uitars_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the UI-TARS Desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uitars_desktop_memory_search(query: str, namespace: str = "uitars_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for UI-TARS Desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uitars_desktop_get_info() -> dict:
    """Return UI-TARS Desktop integration info for discovery/registry."""
    return {
        "name": "UI-TARS Desktop",
        "repo": "https://github.com/bytedance/UI-TARS-desktop",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _UITARS_DESKTOP_AVAILABLE,
        "load_error": _UITARS_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uitars_desktop_available",
            "uitars_desktop_memory_add",
            "uitars_desktop_memory_search",
        ],
    }


__all__ = [
    "is_uitars_desktop_available",
    "uitars_desktop_memory_add",
    "uitars_desktop_memory_search",
    "uitars_desktop_get_info",
]

if _UITARS_DESKTOP_AVAILABLE:
    _logger.info("UI-TARS Desktop adapter configured")
else:
    _logger.debug("UI-TARS Desktop adapter not configured")
