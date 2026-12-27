"""tryton/tryton integration for OKTIMAS.

tryton/tryton (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tryton/tryton

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRYTON_TRYTON_URL',)
_TRYTON_TRYTON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRYTON_TRYTON_ENDPOINT = _val
        break
_TRYTON_TRYTON_AVAILABLE = bool(_TRYTON_TRYTON_ENDPOINT)
_TRYTON_TRYTON_IMPORT_ERROR = None if _TRYTON_TRYTON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tryton/tryton adapter"
)


_logger = logging.getLogger("oktimas.tryton_tryton")


def is_tryton_tryton_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRYTON_TRYTON_AVAILABLE


def tryton_tryton_memory_add(text: str, namespace: str = "tryton_tryton") -> str:
    """Store a note in the OKTIMAS memory layer under the tryton/tryton namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tryton_tryton_memory_search(query: str, namespace: str = "tryton_tryton", k: int = 3) -> list:
    """Search OKTIMAS memory for tryton/tryton notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tryton_tryton_get_info() -> dict:
    """Return tryton/tryton integration info for discovery/registry."""
    return {
        "name": "tryton/tryton",
        "repo": "https://github.com/tryton/tryton",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRYTON_TRYTON_AVAILABLE,
        "load_error": _TRYTON_TRYTON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tryton_tryton_available",
            "tryton_tryton_memory_add",
            "tryton_tryton_memory_search",
        ],
    }


__all__ = [
    "is_tryton_tryton_available",
    "tryton_tryton_memory_add",
    "tryton_tryton_memory_search",
    "tryton_tryton_get_info",
]

if _TRYTON_TRYTON_AVAILABLE:
    _logger.info("tryton/tryton adapter configured")
else:
    _logger.debug("tryton/tryton adapter not configured")
