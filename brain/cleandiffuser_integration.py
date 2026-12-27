"""cleanDiffuser integration for OKTIMAS.

cleanDiffuser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cleandiffuserteam/cleandiffuser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLEANDIFFUSER_URL',)
_CLEANDIFFUSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLEANDIFFUSER_ENDPOINT = _val
        break
_CLEANDIFFUSER_AVAILABLE = bool(_CLEANDIFFUSER_ENDPOINT)
_CLEANDIFFUSER_IMPORT_ERROR = None if _CLEANDIFFUSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cleanDiffuser adapter"
)


_logger = logging.getLogger("oktimas.cleandiffuser")


def is_cleandiffuser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLEANDIFFUSER_AVAILABLE


def cleandiffuser_memory_add(text: str, namespace: str = "cleandiffuser") -> str:
    """Store a note in the OKTIMAS memory layer under the cleanDiffuser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cleandiffuser_memory_search(query: str, namespace: str = "cleandiffuser", k: int = 3) -> list:
    """Search OKTIMAS memory for cleanDiffuser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cleandiffuser_get_info() -> dict:
    """Return cleanDiffuser integration info for discovery/registry."""
    return {
        "name": "cleanDiffuser",
        "repo": "https://github.com/cleandiffuserteam/cleandiffuser",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLEANDIFFUSER_AVAILABLE,
        "load_error": _CLEANDIFFUSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cleandiffuser_available",
            "cleandiffuser_memory_add",
            "cleandiffuser_memory_search",
        ],
    }


__all__ = [
    "is_cleandiffuser_available",
    "cleandiffuser_memory_add",
    "cleandiffuser_memory_search",
    "cleandiffuser_get_info",
]

if _CLEANDIFFUSER_AVAILABLE:
    _logger.info("cleanDiffuser adapter configured")
else:
    _logger.debug("cleanDiffuser adapter not configured")
