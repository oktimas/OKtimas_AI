"""cass_memory_system integration for OKTIMAS.

cass_memory_system (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dicklesworthstone/cass_memory_system

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CASS_MEMORY_SYSTEM_URL',)
_CASS_MEMORY_SYSTEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CASS_MEMORY_SYSTEM_ENDPOINT = _val
        break
_CASS_MEMORY_SYSTEM_AVAILABLE = bool(_CASS_MEMORY_SYSTEM_ENDPOINT)
_CASS_MEMORY_SYSTEM_IMPORT_ERROR = None if _CASS_MEMORY_SYSTEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cass_memory_system adapter"
)


_logger = logging.getLogger("oktimas.cass_memory_system")


def is_cass_memory_system_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CASS_MEMORY_SYSTEM_AVAILABLE


def cass_memory_system_memory_add(text: str, namespace: str = "cass_memory_system") -> str:
    """Store a note in the OKTIMAS memory layer under the cass_memory_system namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cass_memory_system_memory_search(query: str, namespace: str = "cass_memory_system", k: int = 3) -> list:
    """Search OKTIMAS memory for cass_memory_system notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cass_memory_system_get_info() -> dict:
    """Return cass_memory_system integration info for discovery/registry."""
    return {
        "name": "cass_memory_system",
        "repo": "https://github.com/dicklesworthstone/cass_memory_system",
        "license": "unverified",
        "kind": "adapter",
        "available": _CASS_MEMORY_SYSTEM_AVAILABLE,
        "load_error": _CASS_MEMORY_SYSTEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cass_memory_system_available",
            "cass_memory_system_memory_add",
            "cass_memory_system_memory_search",
        ],
    }


__all__ = [
    "is_cass_memory_system_available",
    "cass_memory_system_memory_add",
    "cass_memory_system_memory_search",
    "cass_memory_system_get_info",
]

if _CASS_MEMORY_SYSTEM_AVAILABLE:
    _logger.info("cass_memory_system adapter configured")
else:
    _logger.debug("cass_memory_system adapter not configured")
