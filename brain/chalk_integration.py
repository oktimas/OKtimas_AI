"""chalk integration for OKTIMAS.

chalk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chalk/chalk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHALK_URL',)
_CHALK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHALK_ENDPOINT = _val
        break
_CHALK_AVAILABLE = bool(_CHALK_ENDPOINT)
_CHALK_IMPORT_ERROR = None if _CHALK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chalk adapter"
)


_logger = logging.getLogger("oktimas.chalk")


def is_chalk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHALK_AVAILABLE


def chalk_memory_add(text: str, namespace: str = "chalk") -> str:
    """Store a note in the OKTIMAS memory layer under the chalk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chalk_memory_search(query: str, namespace: str = "chalk", k: int = 3) -> list:
    """Search OKTIMAS memory for chalk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chalk_get_info() -> dict:
    """Return chalk integration info for discovery/registry."""
    return {
        "name": "chalk",
        "repo": "https://github.com/chalk/chalk",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHALK_AVAILABLE,
        "load_error": _CHALK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chalk_available",
            "chalk_memory_add",
            "chalk_memory_search",
        ],
    }


__all__ = [
    "is_chalk_available",
    "chalk_memory_add",
    "chalk_memory_search",
    "chalk_get_info",
]

if _CHALK_AVAILABLE:
    _logger.info("chalk adapter configured")
else:
    _logger.debug("chalk adapter not configured")
