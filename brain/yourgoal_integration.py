"""yourgoal integration for OKTIMAS.

yourgoal (MIT) [62] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pj4533/yourgoal

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YOURGOAL_URL',)
_YOURGOAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YOURGOAL_ENDPOINT = _val
        break
_YOURGOAL_AVAILABLE = bool(_YOURGOAL_ENDPOINT)
_YOURGOAL_IMPORT_ERROR = None if _YOURGOAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yourgoal adapter"
)


_logger = logging.getLogger("oktimas.yourgoal")


def is_yourgoal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YOURGOAL_AVAILABLE


def yourgoal_memory_add(text: str, namespace: str = "yourgoal") -> str:
    """Store a note in the OKTIMAS memory layer under the yourgoal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yourgoal_memory_search(query: str, namespace: str = "yourgoal", k: int = 3) -> list:
    """Search OKTIMAS memory for yourgoal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yourgoal_get_info() -> dict:
    """Return yourgoal integration info for discovery/registry."""
    return {
        "name": "yourgoal",
        "repo": "https://github.com/pj4533/yourgoal",
        "license": "MIT",
        "kind": "adapter",
        "available": _YOURGOAL_AVAILABLE,
        "load_error": _YOURGOAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yourgoal_available",
            "yourgoal_memory_add",
            "yourgoal_memory_search",
        ],
    }


__all__ = [
    "is_yourgoal_available",
    "yourgoal_memory_add",
    "yourgoal_memory_search",
    "yourgoal_get_info",
]

if _YOURGOAL_AVAILABLE:
    _logger.info("yourgoal adapter configured")
else:
    _logger.debug("yourgoal adapter not configured")
