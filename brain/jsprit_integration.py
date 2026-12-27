"""jsprit integration for OKTIMAS.

jsprit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/graphhopper/jsprit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JSPRIT_URL',)
_JSPRIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JSPRIT_ENDPOINT = _val
        break
_JSPRIT_AVAILABLE = bool(_JSPRIT_ENDPOINT)
_JSPRIT_IMPORT_ERROR = None if _JSPRIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jsprit adapter"
)


_logger = logging.getLogger("oktimas.jsprit")


def is_jsprit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JSPRIT_AVAILABLE


def jsprit_memory_add(text: str, namespace: str = "jsprit") -> str:
    """Store a note in the OKTIMAS memory layer under the jsprit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jsprit_memory_search(query: str, namespace: str = "jsprit", k: int = 3) -> list:
    """Search OKTIMAS memory for jsprit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jsprit_get_info() -> dict:
    """Return jsprit integration info for discovery/registry."""
    return {
        "name": "jsprit",
        "repo": "https://github.com/graphhopper/jsprit",
        "license": "unverified",
        "kind": "adapter",
        "available": _JSPRIT_AVAILABLE,
        "load_error": _JSPRIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jsprit_available",
            "jsprit_memory_add",
            "jsprit_memory_search",
        ],
    }


__all__ = [
    "is_jsprit_available",
    "jsprit_memory_add",
    "jsprit_memory_search",
    "jsprit_get_info",
]

if _JSPRIT_AVAILABLE:
    _logger.info("jsprit adapter configured")
else:
    _logger.debug("jsprit adapter not configured")
