"""BelledonneCommunications/linphone-desktop integration for OKTIMAS.

BelledonneCommunications/linphone-desktop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/belledonnecommunications/linphone-desktop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_URL',)
_BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_ENDPOINT = _val
        break
_BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_AVAILABLE = bool(_BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_ENDPOINT)
_BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_IMPORT_ERROR = None if _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BelledonneCommunications/linphone-desktop adapter"
)


_logger = logging.getLogger("oktimas.belledonnecommunications_linphone_desktop")


def is_belledonnecommunications_linphone_desktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_AVAILABLE


def belledonnecommunications_linphone_desktop_memory_add(text: str, namespace: str = "belledonnecommunications_linphone_desktop") -> str:
    """Store a note in the OKTIMAS memory layer under the BelledonneCommunications/linphone-desktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def belledonnecommunications_linphone_desktop_memory_search(query: str, namespace: str = "belledonnecommunications_linphone_desktop", k: int = 3) -> list:
    """Search OKTIMAS memory for BelledonneCommunications/linphone-desktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def belledonnecommunications_linphone_desktop_get_info() -> dict:
    """Return BelledonneCommunications/linphone-desktop integration info for discovery/registry."""
    return {
        "name": "BelledonneCommunications/linphone-desktop",
        "repo": "https://github.com/belledonnecommunications/linphone-desktop",
        "license": "unverified",
        "kind": "adapter",
        "available": _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_AVAILABLE,
        "load_error": _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_belledonnecommunications_linphone_desktop_available",
            "belledonnecommunications_linphone_desktop_memory_add",
            "belledonnecommunications_linphone_desktop_memory_search",
        ],
    }


__all__ = [
    "is_belledonnecommunications_linphone_desktop_available",
    "belledonnecommunications_linphone_desktop_memory_add",
    "belledonnecommunications_linphone_desktop_memory_search",
    "belledonnecommunications_linphone_desktop_get_info",
]

if _BELLEDONNECOMMUNICATIONS_LINPHONE_DESKTOP_AVAILABLE:
    _logger.info("BelledonneCommunications/linphone-desktop adapter configured")
else:
    _logger.debug("BelledonneCommunications/linphone-desktop adapter not configured")
