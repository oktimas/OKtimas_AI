"""Star-Office-UI integration for OKTIMAS.

Star-Office-UI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ringhyacinth/star-office-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STAR_OFFICE_UI_URL',)
_STAR_OFFICE_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STAR_OFFICE_UI_ENDPOINT = _val
        break
_STAR_OFFICE_UI_AVAILABLE = bool(_STAR_OFFICE_UI_ENDPOINT)
_STAR_OFFICE_UI_IMPORT_ERROR = None if _STAR_OFFICE_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Star-Office-UI adapter"
)


_logger = logging.getLogger("oktimas.star_office_ui")


def is_star_office_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STAR_OFFICE_UI_AVAILABLE


def star_office_ui_memory_add(text: str, namespace: str = "star_office_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the Star-Office-UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def star_office_ui_memory_search(query: str, namespace: str = "star_office_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for Star-Office-UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def star_office_ui_get_info() -> dict:
    """Return Star-Office-UI integration info for discovery/registry."""
    return {
        "name": "Star-Office-UI",
        "repo": "https://github.com/ringhyacinth/star-office-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _STAR_OFFICE_UI_AVAILABLE,
        "load_error": _STAR_OFFICE_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_star_office_ui_available",
            "star_office_ui_memory_add",
            "star_office_ui_memory_search",
        ],
    }


__all__ = [
    "is_star_office_ui_available",
    "star_office_ui_memory_add",
    "star_office_ui_memory_search",
    "star_office_ui_get_info",
]

if _STAR_OFFICE_UI_AVAILABLE:
    _logger.info("Star-Office-UI adapter configured")
else:
    _logger.debug("Star-Office-UI adapter not configured")
