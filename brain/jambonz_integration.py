"""Jambonz integration for OKTIMAS.

Jambonz (unverified) [215] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jambonz/jambonz-feature-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JAMBONZ_URL',)
_JAMBONZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JAMBONZ_ENDPOINT = _val
        break
_JAMBONZ_AVAILABLE = bool(_JAMBONZ_ENDPOINT)
_JAMBONZ_IMPORT_ERROR = None if _JAMBONZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jambonz adapter"
)


_logger = logging.getLogger("oktimas.jambonz")


def is_jambonz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JAMBONZ_AVAILABLE


def jambonz_memory_add(text: str, namespace: str = "jambonz") -> str:
    """Store a note in the OKTIMAS memory layer under the Jambonz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jambonz_memory_search(query: str, namespace: str = "jambonz", k: int = 3) -> list:
    """Search OKTIMAS memory for Jambonz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jambonz_get_info() -> dict:
    """Return Jambonz integration info for discovery/registry."""
    return {
        "name": "Jambonz",
        "repo": "https://github.com/jambonz/jambonz-feature-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _JAMBONZ_AVAILABLE,
        "load_error": _JAMBONZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jambonz_available",
            "jambonz_memory_add",
            "jambonz_memory_search",
        ],
    }


__all__ = [
    "is_jambonz_available",
    "jambonz_memory_add",
    "jambonz_memory_search",
    "jambonz_get_info",
]

if _JAMBONZ_AVAILABLE:
    _logger.info("Jambonz adapter configured")
else:
    _logger.debug("Jambonz adapter not configured")
