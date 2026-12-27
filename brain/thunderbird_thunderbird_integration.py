"""thunderbird/thunderbird integration for OKTIMAS.

thunderbird/thunderbird (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thunderbird/thunderbird

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THUNDERBIRD_THUNDERBIRD_URL',)
_THUNDERBIRD_THUNDERBIRD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THUNDERBIRD_THUNDERBIRD_ENDPOINT = _val
        break
_THUNDERBIRD_THUNDERBIRD_AVAILABLE = bool(_THUNDERBIRD_THUNDERBIRD_ENDPOINT)
_THUNDERBIRD_THUNDERBIRD_IMPORT_ERROR = None if _THUNDERBIRD_THUNDERBIRD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the thunderbird/thunderbird adapter"
)


_logger = logging.getLogger("oktimas.thunderbird_thunderbird")


def is_thunderbird_thunderbird_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THUNDERBIRD_THUNDERBIRD_AVAILABLE


def thunderbird_thunderbird_memory_add(text: str, namespace: str = "thunderbird_thunderbird") -> str:
    """Store a note in the OKTIMAS memory layer under the thunderbird/thunderbird namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thunderbird_thunderbird_memory_search(query: str, namespace: str = "thunderbird_thunderbird", k: int = 3) -> list:
    """Search OKTIMAS memory for thunderbird/thunderbird notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thunderbird_thunderbird_get_info() -> dict:
    """Return thunderbird/thunderbird integration info for discovery/registry."""
    return {
        "name": "thunderbird/thunderbird",
        "repo": "https://github.com/thunderbird/thunderbird",
        "license": "unverified",
        "kind": "adapter",
        "available": _THUNDERBIRD_THUNDERBIRD_AVAILABLE,
        "load_error": _THUNDERBIRD_THUNDERBIRD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thunderbird_thunderbird_available",
            "thunderbird_thunderbird_memory_add",
            "thunderbird_thunderbird_memory_search",
        ],
    }


__all__ = [
    "is_thunderbird_thunderbird_available",
    "thunderbird_thunderbird_memory_add",
    "thunderbird_thunderbird_memory_search",
    "thunderbird_thunderbird_get_info",
]

if _THUNDERBIRD_THUNDERBIRD_AVAILABLE:
    _logger.info("thunderbird/thunderbird adapter configured")
else:
    _logger.debug("thunderbird/thunderbird adapter not configured")
