"""toggl/toggl-button integration for OKTIMAS.

toggl/toggl-button (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/toggl/toggl-button

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOGGL_TOGGL_BUTTON_URL',)
_TOGGL_TOGGL_BUTTON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOGGL_TOGGL_BUTTON_ENDPOINT = _val
        break
_TOGGL_TOGGL_BUTTON_AVAILABLE = bool(_TOGGL_TOGGL_BUTTON_ENDPOINT)
_TOGGL_TOGGL_BUTTON_IMPORT_ERROR = None if _TOGGL_TOGGL_BUTTON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the toggl/toggl-button adapter"
)


_logger = logging.getLogger("oktimas.toggl_toggl_button")


def is_toggl_toggl_button_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOGGL_TOGGL_BUTTON_AVAILABLE


def toggl_toggl_button_memory_add(text: str, namespace: str = "toggl_toggl_button") -> str:
    """Store a note in the OKTIMAS memory layer under the toggl/toggl-button namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def toggl_toggl_button_memory_search(query: str, namespace: str = "toggl_toggl_button", k: int = 3) -> list:
    """Search OKTIMAS memory for toggl/toggl-button notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def toggl_toggl_button_get_info() -> dict:
    """Return toggl/toggl-button integration info for discovery/registry."""
    return {
        "name": "toggl/toggl-button",
        "repo": "https://github.com/toggl/toggl-button",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOGGL_TOGGL_BUTTON_AVAILABLE,
        "load_error": _TOGGL_TOGGL_BUTTON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_toggl_toggl_button_available",
            "toggl_toggl_button_memory_add",
            "toggl_toggl_button_memory_search",
        ],
    }


__all__ = [
    "is_toggl_toggl_button_available",
    "toggl_toggl_button_memory_add",
    "toggl_toggl_button_memory_search",
    "toggl_toggl_button_get_info",
]

if _TOGGL_TOGGL_BUTTON_AVAILABLE:
    _logger.info("toggl/toggl-button adapter configured")
else:
    _logger.debug("toggl/toggl-button adapter not configured")
