"""Maestro (Doriandarko) integration for OKTIMAS.

Maestro (Doriandarko) (unverified) [296] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Doriandarko/maestro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAESTRO_DORIANDARKO_URL',)
_MAESTRO_DORIANDARKO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAESTRO_DORIANDARKO_ENDPOINT = _val
        break
_MAESTRO_DORIANDARKO_AVAILABLE = bool(_MAESTRO_DORIANDARKO_ENDPOINT)
_MAESTRO_DORIANDARKO_IMPORT_ERROR = None if _MAESTRO_DORIANDARKO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Maestro (Doriandarko) adapter"
)


_logger = logging.getLogger("oktimas.maestro_doriandarko")


def is_maestro_doriandarko_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAESTRO_DORIANDARKO_AVAILABLE


def maestro_doriandarko_memory_add(text: str, namespace: str = "maestro_doriandarko") -> str:
    """Store a note in the OKTIMAS memory layer under the Maestro (Doriandarko) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maestro_doriandarko_memory_search(query: str, namespace: str = "maestro_doriandarko", k: int = 3) -> list:
    """Search OKTIMAS memory for Maestro (Doriandarko) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maestro_doriandarko_get_info() -> dict:
    """Return Maestro (Doriandarko) integration info for discovery/registry."""
    return {
        "name": "Maestro (Doriandarko)",
        "repo": "https://github.com/Doriandarko/maestro",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAESTRO_DORIANDARKO_AVAILABLE,
        "load_error": _MAESTRO_DORIANDARKO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maestro_doriandarko_available",
            "maestro_doriandarko_memory_add",
            "maestro_doriandarko_memory_search",
        ],
    }


__all__ = [
    "is_maestro_doriandarko_available",
    "maestro_doriandarko_memory_add",
    "maestro_doriandarko_memory_search",
    "maestro_doriandarko_get_info",
]

if _MAESTRO_DORIANDARKO_AVAILABLE:
    _logger.info("Maestro (Doriandarko) adapter configured")
else:
    _logger.debug("Maestro (Doriandarko) adapter not configured")
