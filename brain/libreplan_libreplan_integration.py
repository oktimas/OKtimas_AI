"""LibrePlan/LibrePlan integration for OKTIMAS.

LibrePlan/LibrePlan (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibrePlan/LibrePlan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBREPLAN_LIBREPLAN_URL',)
_LIBREPLAN_LIBREPLAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBREPLAN_LIBREPLAN_ENDPOINT = _val
        break
_LIBREPLAN_LIBREPLAN_AVAILABLE = bool(_LIBREPLAN_LIBREPLAN_ENDPOINT)
_LIBREPLAN_LIBREPLAN_IMPORT_ERROR = None if _LIBREPLAN_LIBREPLAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibrePlan/LibrePlan adapter"
)


_logger = logging.getLogger("oktimas.libreplan_libreplan")


def is_libreplan_libreplan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBREPLAN_LIBREPLAN_AVAILABLE


def libreplan_libreplan_memory_add(text: str, namespace: str = "libreplan_libreplan") -> str:
    """Store a note in the OKTIMAS memory layer under the LibrePlan/LibrePlan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libreplan_libreplan_memory_search(query: str, namespace: str = "libreplan_libreplan", k: int = 3) -> list:
    """Search OKTIMAS memory for LibrePlan/LibrePlan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libreplan_libreplan_get_info() -> dict:
    """Return LibrePlan/LibrePlan integration info for discovery/registry."""
    return {
        "name": "LibrePlan/LibrePlan",
        "repo": "https://github.com/LibrePlan/LibrePlan",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBREPLAN_LIBREPLAN_AVAILABLE,
        "load_error": _LIBREPLAN_LIBREPLAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libreplan_libreplan_available",
            "libreplan_libreplan_memory_add",
            "libreplan_libreplan_memory_search",
        ],
    }


__all__ = [
    "is_libreplan_libreplan_available",
    "libreplan_libreplan_memory_add",
    "libreplan_libreplan_memory_search",
    "libreplan_libreplan_get_info",
]

if _LIBREPLAN_LIBREPLAN_AVAILABLE:
    _logger.info("LibrePlan/LibrePlan adapter configured")
else:
    _logger.debug("LibrePlan/LibrePlan adapter not configured")
