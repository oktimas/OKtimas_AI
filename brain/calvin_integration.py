"""CALVIN integration for OKTIMAS.

CALVIN (unverified) [530] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mees/calvin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CALVIN_URL',)
_CALVIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CALVIN_ENDPOINT = _val
        break
_CALVIN_AVAILABLE = bool(_CALVIN_ENDPOINT)
_CALVIN_IMPORT_ERROR = None if _CALVIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CALVIN adapter"
)


_logger = logging.getLogger("oktimas.calvin")


def is_calvin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CALVIN_AVAILABLE


def calvin_memory_add(text: str, namespace: str = "calvin") -> str:
    """Store a note in the OKTIMAS memory layer under the CALVIN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def calvin_memory_search(query: str, namespace: str = "calvin", k: int = 3) -> list:
    """Search OKTIMAS memory for CALVIN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def calvin_get_info() -> dict:
    """Return CALVIN integration info for discovery/registry."""
    return {
        "name": "CALVIN",
        "repo": "https://github.com/mees/calvin",
        "license": "unverified",
        "kind": "adapter",
        "available": _CALVIN_AVAILABLE,
        "load_error": _CALVIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_calvin_available",
            "calvin_memory_add",
            "calvin_memory_search",
        ],
    }


__all__ = [
    "is_calvin_available",
    "calvin_memory_add",
    "calvin_memory_search",
    "calvin_get_info",
]

if _CALVIN_AVAILABLE:
    _logger.info("CALVIN adapter configured")
else:
    _logger.debug("CALVIN adapter not configured")
