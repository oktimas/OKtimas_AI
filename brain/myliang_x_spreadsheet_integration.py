"""myliang/x-spreadsheet integration for OKTIMAS.

myliang/x-spreadsheet (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myliang/x-spreadsheet

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MYLIANG_X_SPREADSHEET_URL',)
_MYLIANG_X_SPREADSHEET_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MYLIANG_X_SPREADSHEET_ENDPOINT = _val
        break
_MYLIANG_X_SPREADSHEET_AVAILABLE = bool(_MYLIANG_X_SPREADSHEET_ENDPOINT)
_MYLIANG_X_SPREADSHEET_IMPORT_ERROR = None if _MYLIANG_X_SPREADSHEET_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the myliang/x-spreadsheet adapter"
)


_logger = logging.getLogger("oktimas.myliang_x_spreadsheet")


def is_myliang_x_spreadsheet_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MYLIANG_X_SPREADSHEET_AVAILABLE


def myliang_x_spreadsheet_memory_add(text: str, namespace: str = "myliang_x_spreadsheet") -> str:
    """Store a note in the OKTIMAS memory layer under the myliang/x-spreadsheet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def myliang_x_spreadsheet_memory_search(query: str, namespace: str = "myliang_x_spreadsheet", k: int = 3) -> list:
    """Search OKTIMAS memory for myliang/x-spreadsheet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def myliang_x_spreadsheet_get_info() -> dict:
    """Return myliang/x-spreadsheet integration info for discovery/registry."""
    return {
        "name": "myliang/x-spreadsheet",
        "repo": "https://github.com/myliang/x-spreadsheet",
        "license": "unverified",
        "kind": "adapter",
        "available": _MYLIANG_X_SPREADSHEET_AVAILABLE,
        "load_error": _MYLIANG_X_SPREADSHEET_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_myliang_x_spreadsheet_available",
            "myliang_x_spreadsheet_memory_add",
            "myliang_x_spreadsheet_memory_search",
        ],
    }


__all__ = [
    "is_myliang_x_spreadsheet_available",
    "myliang_x_spreadsheet_memory_add",
    "myliang_x_spreadsheet_memory_search",
    "myliang_x_spreadsheet_get_info",
]

if _MYLIANG_X_SPREADSHEET_AVAILABLE:
    _logger.info("myliang/x-spreadsheet adapter configured")
else:
    _logger.debug("myliang/x-spreadsheet adapter not configured")
