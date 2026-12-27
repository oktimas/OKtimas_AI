"""whatsmeow integration for OKTIMAS.

whatsmeow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tulir/whatsmeow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHATSMEOW_URL',)
_WHATSMEOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHATSMEOW_ENDPOINT = _val
        break
_WHATSMEOW_AVAILABLE = bool(_WHATSMEOW_ENDPOINT)
_WHATSMEOW_IMPORT_ERROR = None if _WHATSMEOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the whatsmeow adapter"
)


_logger = logging.getLogger("oktimas.whatsmeow")


def is_whatsmeow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHATSMEOW_AVAILABLE


def whatsmeow_memory_add(text: str, namespace: str = "whatsmeow") -> str:
    """Store a note in the OKTIMAS memory layer under the whatsmeow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whatsmeow_memory_search(query: str, namespace: str = "whatsmeow", k: int = 3) -> list:
    """Search OKTIMAS memory for whatsmeow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whatsmeow_get_info() -> dict:
    """Return whatsmeow integration info for discovery/registry."""
    return {
        "name": "whatsmeow",
        "repo": "https://github.com/tulir/whatsmeow",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHATSMEOW_AVAILABLE,
        "load_error": _WHATSMEOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whatsmeow_available",
            "whatsmeow_memory_add",
            "whatsmeow_memory_search",
        ],
    }


__all__ = [
    "is_whatsmeow_available",
    "whatsmeow_memory_add",
    "whatsmeow_memory_search",
    "whatsmeow_get_info",
]

if _WHATSMEOW_AVAILABLE:
    _logger.info("whatsmeow adapter configured")
else:
    _logger.debug("whatsmeow adapter not configured")
