"""redmine/redmine integration for OKTIMAS.

redmine/redmine (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/redmine/redmine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDMINE_REDMINE_URL',)
_REDMINE_REDMINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDMINE_REDMINE_ENDPOINT = _val
        break
_REDMINE_REDMINE_AVAILABLE = bool(_REDMINE_REDMINE_ENDPOINT)
_REDMINE_REDMINE_IMPORT_ERROR = None if _REDMINE_REDMINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the redmine/redmine adapter"
)


_logger = logging.getLogger("oktimas.redmine_redmine")


def is_redmine_redmine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDMINE_REDMINE_AVAILABLE


def redmine_redmine_memory_add(text: str, namespace: str = "redmine_redmine") -> str:
    """Store a note in the OKTIMAS memory layer under the redmine/redmine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redmine_redmine_memory_search(query: str, namespace: str = "redmine_redmine", k: int = 3) -> list:
    """Search OKTIMAS memory for redmine/redmine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redmine_redmine_get_info() -> dict:
    """Return redmine/redmine integration info for discovery/registry."""
    return {
        "name": "redmine/redmine",
        "repo": "https://github.com/redmine/redmine",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDMINE_REDMINE_AVAILABLE,
        "load_error": _REDMINE_REDMINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_redmine_redmine_available",
            "redmine_redmine_memory_add",
            "redmine_redmine_memory_search",
        ],
    }


__all__ = [
    "is_redmine_redmine_available",
    "redmine_redmine_memory_add",
    "redmine_redmine_memory_search",
    "redmine_redmine_get_info",
]

if _REDMINE_REDMINE_AVAILABLE:
    _logger.info("redmine/redmine adapter configured")
else:
    _logger.debug("redmine/redmine adapter not configured")
