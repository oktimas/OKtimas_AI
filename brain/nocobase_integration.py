"""nocobase integration for OKTIMAS.

nocobase (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nocobase/nocobase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOCOBASE_URL',)
_NOCOBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOCOBASE_ENDPOINT = _val
        break
_NOCOBASE_AVAILABLE = bool(_NOCOBASE_ENDPOINT)
_NOCOBASE_IMPORT_ERROR = None if _NOCOBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nocobase adapter"
)


_logger = logging.getLogger("oktimas.nocobase")


def is_nocobase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOCOBASE_AVAILABLE


def nocobase_memory_add(text: str, namespace: str = "nocobase") -> str:
    """Store a note in the OKTIMAS memory layer under the nocobase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nocobase_memory_search(query: str, namespace: str = "nocobase", k: int = 3) -> list:
    """Search OKTIMAS memory for nocobase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nocobase_get_info() -> dict:
    """Return nocobase integration info for discovery/registry."""
    return {
        "name": "nocobase",
        "repo": "https://github.com/nocobase/nocobase",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOCOBASE_AVAILABLE,
        "load_error": _NOCOBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nocobase_available",
            "nocobase_memory_add",
            "nocobase_memory_search",
        ],
    }


__all__ = [
    "is_nocobase_available",
    "nocobase_memory_add",
    "nocobase_memory_search",
    "nocobase_get_info",
]

if _NOCOBASE_AVAILABLE:
    _logger.info("nocobase adapter configured")
else:
    _logger.debug("nocobase adapter not configured")
