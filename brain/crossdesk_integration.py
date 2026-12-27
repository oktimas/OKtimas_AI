"""crossdesk integration for OKTIMAS.

crossdesk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kunkundi/crossdesk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CROSSDESK_URL',)
_CROSSDESK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CROSSDESK_ENDPOINT = _val
        break
_CROSSDESK_AVAILABLE = bool(_CROSSDESK_ENDPOINT)
_CROSSDESK_IMPORT_ERROR = None if _CROSSDESK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the crossdesk adapter"
)


_logger = logging.getLogger("oktimas.crossdesk")


def is_crossdesk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CROSSDESK_AVAILABLE


def crossdesk_memory_add(text: str, namespace: str = "crossdesk") -> str:
    """Store a note in the OKTIMAS memory layer under the crossdesk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def crossdesk_memory_search(query: str, namespace: str = "crossdesk", k: int = 3) -> list:
    """Search OKTIMAS memory for crossdesk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def crossdesk_get_info() -> dict:
    """Return crossdesk integration info for discovery/registry."""
    return {
        "name": "crossdesk",
        "repo": "https://github.com/kunkundi/crossdesk",
        "license": "unverified",
        "kind": "adapter",
        "available": _CROSSDESK_AVAILABLE,
        "load_error": _CROSSDESK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_crossdesk_available",
            "crossdesk_memory_add",
            "crossdesk_memory_search",
        ],
    }


__all__ = [
    "is_crossdesk_available",
    "crossdesk_memory_add",
    "crossdesk_memory_search",
    "crossdesk_get_info",
]

if _CROSSDESK_AVAILABLE:
    _logger.info("crossdesk adapter configured")
else:
    _logger.debug("crossdesk adapter not configured")
