"""openui integration for OKTIMAS.

openui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thesysdev/openui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENUI_URL',)
_OPENUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENUI_ENDPOINT = _val
        break
_OPENUI_AVAILABLE = bool(_OPENUI_ENDPOINT)
_OPENUI_IMPORT_ERROR = None if _OPENUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openui adapter"
)


_logger = logging.getLogger("oktimas.openui")


def is_openui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENUI_AVAILABLE


def openui_memory_add(text: str, namespace: str = "openui") -> str:
    """Store a note in the OKTIMAS memory layer under the openui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openui_memory_search(query: str, namespace: str = "openui", k: int = 3) -> list:
    """Search OKTIMAS memory for openui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openui_get_info() -> dict:
    """Return openui integration info for discovery/registry."""
    return {
        "name": "openui",
        "repo": "https://github.com/thesysdev/openui",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENUI_AVAILABLE,
        "load_error": _OPENUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openui_available",
            "openui_memory_add",
            "openui_memory_search",
        ],
    }


__all__ = [
    "is_openui_available",
    "openui_memory_add",
    "openui_memory_search",
    "openui_get_info",
]

if _OPENUI_AVAILABLE:
    _logger.info("openui adapter configured")
else:
    _logger.debug("openui adapter not configured")
