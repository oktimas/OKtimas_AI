"""unique-user-memory integration for OKTIMAS.

unique-user-memory (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unique-user-memory/unique-user-memory

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNIQUE_USER_MEMORY_URL',)
_UNIQUE_USER_MEMORY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNIQUE_USER_MEMORY_ENDPOINT = _val
        break
_UNIQUE_USER_MEMORY_AVAILABLE = bool(_UNIQUE_USER_MEMORY_ENDPOINT)
_UNIQUE_USER_MEMORY_IMPORT_ERROR = None if _UNIQUE_USER_MEMORY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the unique-user-memory adapter"
)


_logger = logging.getLogger("oktimas.unique_user_memory")


def is_unique_user_memory_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNIQUE_USER_MEMORY_AVAILABLE


def unique_user_memory_memory_add(text: str, namespace: str = "unique_user_memory") -> str:
    """Store a note in the OKTIMAS memory layer under the unique-user-memory namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unique_user_memory_memory_search(query: str, namespace: str = "unique_user_memory", k: int = 3) -> list:
    """Search OKTIMAS memory for unique-user-memory notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unique_user_memory_get_info() -> dict:
    """Return unique-user-memory integration info for discovery/registry."""
    return {
        "name": "unique-user-memory",
        "repo": "https://github.com/unique-user-memory/unique-user-memory",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNIQUE_USER_MEMORY_AVAILABLE,
        "load_error": _UNIQUE_USER_MEMORY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unique_user_memory_available",
            "unique_user_memory_memory_add",
            "unique_user_memory_memory_search",
        ],
    }


__all__ = [
    "is_unique_user_memory_available",
    "unique_user_memory_memory_add",
    "unique_user_memory_memory_search",
    "unique_user_memory_get_info",
]

if _UNIQUE_USER_MEMORY_AVAILABLE:
    _logger.info("unique-user-memory adapter configured")
else:
    _logger.debug("unique-user-memory adapter not configured")
