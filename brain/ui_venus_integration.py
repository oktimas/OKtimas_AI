"""UI-Venus integration for OKTIMAS.

UI-Venus (unverified) [145] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inclusionAI/UI-Venus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UI_VENUS_URL',)
_UI_VENUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UI_VENUS_ENDPOINT = _val
        break
_UI_VENUS_AVAILABLE = bool(_UI_VENUS_ENDPOINT)
_UI_VENUS_IMPORT_ERROR = None if _UI_VENUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UI-Venus adapter"
)


_logger = logging.getLogger("oktimas.ui_venus")


def is_ui_venus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UI_VENUS_AVAILABLE


def ui_venus_memory_add(text: str, namespace: str = "ui_venus") -> str:
    """Store a note in the OKTIMAS memory layer under the UI-Venus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ui_venus_memory_search(query: str, namespace: str = "ui_venus", k: int = 3) -> list:
    """Search OKTIMAS memory for UI-Venus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ui_venus_get_info() -> dict:
    """Return UI-Venus integration info for discovery/registry."""
    return {
        "name": "UI-Venus",
        "repo": "https://github.com/inclusionAI/UI-Venus",
        "license": "unverified",
        "kind": "adapter",
        "available": _UI_VENUS_AVAILABLE,
        "load_error": _UI_VENUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ui_venus_available",
            "ui_venus_memory_add",
            "ui_venus_memory_search",
        ],
    }


__all__ = [
    "is_ui_venus_available",
    "ui_venus_memory_add",
    "ui_venus_memory_search",
    "ui_venus_get_info",
]

if _UI_VENUS_AVAILABLE:
    _logger.info("UI-Venus adapter configured")
else:
    _logger.debug("UI-Venus adapter not configured")
