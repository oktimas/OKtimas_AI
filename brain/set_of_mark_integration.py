"""Set-of-Mark integration for OKTIMAS.

Set-of-Mark (unverified) [39] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/SoM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SET_OF_MARK_URL',)
_SET_OF_MARK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SET_OF_MARK_ENDPOINT = _val
        break
_SET_OF_MARK_AVAILABLE = bool(_SET_OF_MARK_ENDPOINT)
_SET_OF_MARK_IMPORT_ERROR = None if _SET_OF_MARK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Set-of-Mark adapter"
)


_logger = logging.getLogger("oktimas.set_of_mark")


def is_set_of_mark_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SET_OF_MARK_AVAILABLE


def set_of_mark_memory_add(text: str, namespace: str = "set_of_mark") -> str:
    """Store a note in the OKTIMAS memory layer under the Set-of-Mark namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def set_of_mark_memory_search(query: str, namespace: str = "set_of_mark", k: int = 3) -> list:
    """Search OKTIMAS memory for Set-of-Mark notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def set_of_mark_get_info() -> dict:
    """Return Set-of-Mark integration info for discovery/registry."""
    return {
        "name": "Set-of-Mark",
        "repo": "https://github.com/microsoft/SoM",
        "license": "unverified",
        "kind": "adapter",
        "available": _SET_OF_MARK_AVAILABLE,
        "load_error": _SET_OF_MARK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_set_of_mark_available",
            "set_of_mark_memory_add",
            "set_of_mark_memory_search",
        ],
    }


__all__ = [
    "is_set_of_mark_available",
    "set_of_mark_memory_add",
    "set_of_mark_memory_search",
    "set_of_mark_get_info",
]

if _SET_OF_MARK_AVAILABLE:
    _logger.info("Set-of-Mark adapter configured")
else:
    _logger.debug("Set-of-Mark adapter not configured")
