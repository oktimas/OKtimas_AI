"""overhangio/tutor integration for OKTIMAS.

overhangio/tutor (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/overhangio/tutor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OVERHANGIO_TUTOR_URL',)
_OVERHANGIO_TUTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OVERHANGIO_TUTOR_ENDPOINT = _val
        break
_OVERHANGIO_TUTOR_AVAILABLE = bool(_OVERHANGIO_TUTOR_ENDPOINT)
_OVERHANGIO_TUTOR_IMPORT_ERROR = None if _OVERHANGIO_TUTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the overhangio/tutor adapter"
)


_logger = logging.getLogger("oktimas.overhangio_tutor")


def is_overhangio_tutor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OVERHANGIO_TUTOR_AVAILABLE


def overhangio_tutor_memory_add(text: str, namespace: str = "overhangio_tutor") -> str:
    """Store a note in the OKTIMAS memory layer under the overhangio/tutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def overhangio_tutor_memory_search(query: str, namespace: str = "overhangio_tutor", k: int = 3) -> list:
    """Search OKTIMAS memory for overhangio/tutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def overhangio_tutor_get_info() -> dict:
    """Return overhangio/tutor integration info for discovery/registry."""
    return {
        "name": "overhangio/tutor",
        "repo": "https://github.com/overhangio/tutor",
        "license": "unverified",
        "kind": "adapter",
        "available": _OVERHANGIO_TUTOR_AVAILABLE,
        "load_error": _OVERHANGIO_TUTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_overhangio_tutor_available",
            "overhangio_tutor_memory_add",
            "overhangio_tutor_memory_search",
        ],
    }


__all__ = [
    "is_overhangio_tutor_available",
    "overhangio_tutor_memory_add",
    "overhangio_tutor_memory_search",
    "overhangio_tutor_get_info",
]

if _OVERHANGIO_TUTOR_AVAILABLE:
    _logger.info("overhangio/tutor adapter configured")
else:
    _logger.debug("overhangio/tutor adapter not configured")
