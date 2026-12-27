"""RADIUSdesk/radiusdesk integration for OKTIMAS.

RADIUSdesk/radiusdesk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RADIUSdesk/radiusdesk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RADIUSDESK_RADIUSDESK_URL',)
_RADIUSDESK_RADIUSDESK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RADIUSDESK_RADIUSDESK_ENDPOINT = _val
        break
_RADIUSDESK_RADIUSDESK_AVAILABLE = bool(_RADIUSDESK_RADIUSDESK_ENDPOINT)
_RADIUSDESK_RADIUSDESK_IMPORT_ERROR = None if _RADIUSDESK_RADIUSDESK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RADIUSdesk/radiusdesk adapter"
)


_logger = logging.getLogger("oktimas.radiusdesk_radiusdesk")


def is_radiusdesk_radiusdesk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RADIUSDESK_RADIUSDESK_AVAILABLE


def radiusdesk_radiusdesk_memory_add(text: str, namespace: str = "radiusdesk_radiusdesk") -> str:
    """Store a note in the OKTIMAS memory layer under the RADIUSdesk/radiusdesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def radiusdesk_radiusdesk_memory_search(query: str, namespace: str = "radiusdesk_radiusdesk", k: int = 3) -> list:
    """Search OKTIMAS memory for RADIUSdesk/radiusdesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def radiusdesk_radiusdesk_get_info() -> dict:
    """Return RADIUSdesk/radiusdesk integration info for discovery/registry."""
    return {
        "name": "RADIUSdesk/radiusdesk",
        "repo": "https://github.com/RADIUSdesk/radiusdesk",
        "license": "unverified",
        "kind": "adapter",
        "available": _RADIUSDESK_RADIUSDESK_AVAILABLE,
        "load_error": _RADIUSDESK_RADIUSDESK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_radiusdesk_radiusdesk_available",
            "radiusdesk_radiusdesk_memory_add",
            "radiusdesk_radiusdesk_memory_search",
        ],
    }


__all__ = [
    "is_radiusdesk_radiusdesk_available",
    "radiusdesk_radiusdesk_memory_add",
    "radiusdesk_radiusdesk_memory_search",
    "radiusdesk_radiusdesk_get_info",
]

if _RADIUSDESK_RADIUSDESK_AVAILABLE:
    _logger.info("RADIUSdesk/radiusdesk adapter configured")
else:
    _logger.debug("RADIUSdesk/radiusdesk adapter not configured")
