"""AutoHotkey integration for OKTIMAS.

AutoHotkey (unverified) [71] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AutoHotkey/AutoHotkey

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOHOTKEY_URL',)
_AUTOHOTKEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOHOTKEY_ENDPOINT = _val
        break
_AUTOHOTKEY_AVAILABLE = bool(_AUTOHOTKEY_ENDPOINT)
_AUTOHOTKEY_IMPORT_ERROR = None if _AUTOHOTKEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoHotkey adapter"
)


_logger = logging.getLogger("oktimas.autohotkey")


def is_autohotkey_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOHOTKEY_AVAILABLE


def autohotkey_memory_add(text: str, namespace: str = "autohotkey") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoHotkey namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autohotkey_memory_search(query: str, namespace: str = "autohotkey", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoHotkey notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autohotkey_get_info() -> dict:
    """Return AutoHotkey integration info for discovery/registry."""
    return {
        "name": "AutoHotkey",
        "repo": "https://github.com/AutoHotkey/AutoHotkey",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOHOTKEY_AVAILABLE,
        "load_error": _AUTOHOTKEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autohotkey_available",
            "autohotkey_memory_add",
            "autohotkey_memory_search",
        ],
    }


__all__ = [
    "is_autohotkey_available",
    "autohotkey_memory_add",
    "autohotkey_memory_search",
    "autohotkey_get_info",
]

if _AUTOHOTKEY_AVAILABLE:
    _logger.info("AutoHotkey adapter configured")
else:
    _logger.debug("AutoHotkey adapter not configured")
