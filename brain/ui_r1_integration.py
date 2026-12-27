"""UI-R1 integration for OKTIMAS.

UI-R1 (unverified) [8] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lll6gg/UI-R1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UI_R1_URL',)
_UI_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UI_R1_ENDPOINT = _val
        break
_UI_R1_AVAILABLE = bool(_UI_R1_ENDPOINT)
_UI_R1_IMPORT_ERROR = None if _UI_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UI-R1 adapter"
)


_logger = logging.getLogger("oktimas.ui_r1")


def is_ui_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UI_R1_AVAILABLE


def ui_r1_memory_add(text: str, namespace: str = "ui_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the UI-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ui_r1_memory_search(query: str, namespace: str = "ui_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for UI-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ui_r1_get_info() -> dict:
    """Return UI-R1 integration info for discovery/registry."""
    return {
        "name": "UI-R1",
        "repo": "https://github.com/lll6gg/UI-R1",
        "license": "unverified",
        "kind": "adapter",
        "available": _UI_R1_AVAILABLE,
        "load_error": _UI_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ui_r1_available",
            "ui_r1_memory_add",
            "ui_r1_memory_search",
        ],
    }


__all__ = [
    "is_ui_r1_available",
    "ui_r1_memory_add",
    "ui_r1_memory_search",
    "ui_r1_get_info",
]

if _UI_R1_AVAILABLE:
    _logger.info("UI-R1 adapter configured")
else:
    _logger.debug("UI-R1 adapter not configured")
