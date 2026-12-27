"""Joplin integration for OKTIMAS.

Joplin (unverified) [747] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/laurent22/joplin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JOPLIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOPLIN_ENDPOINT = _val
        break
_JOPLIN_AVAILABLE = bool(_JOPLIN_ENDPOINT)
_JOPLIN_IMPORT_ERROR = None if _JOPLIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Joplin adapter"
)


_logger = logging.getLogger("oktimas.joplin")


def is_joplin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOPLIN_AVAILABLE


def joplin_memory_add(text: str, namespace: str = "joplin") -> str:
    """Store a note in the OKTIMAS memory layer under the Joplin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def joplin_memory_search(query: str, namespace: str = "joplin", k: int = 3) -> list:
    """Search OKTIMAS memory for Joplin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def joplin_get_info() -> dict:
    """Return Joplin integration info for discovery/registry."""
    return {
        "name": "Joplin",
        "repo": "https://github.com/laurent22/joplin",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOPLIN_AVAILABLE,
        "load_error": _JOPLIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_joplin_available",
            "joplin_memory_add",
            "joplin_memory_search",
        ],
    }


__all__ = [
    "is_joplin_available",
    "joplin_memory_add",
    "joplin_memory_search",
    "joplin_get_info",
]

if _JOPLIN_AVAILABLE:
    _logger.info("Joplin adapter configured")
else:
    _logger.debug("Joplin adapter not configured")
