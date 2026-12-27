"""PatrickJS/awesome-cursorrules integration for OKTIMAS.

PatrickJS/awesome-cursorrules (CC0-1.0) [1630] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PatrickJS/awesome-cursorrules

License: CC0-1.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_CURSORRULES_URL',)
_AWESOME_CURSORRULES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_CURSORRULES_ENDPOINT = _val
        break
_AWESOME_CURSORRULES_AVAILABLE = bool(_AWESOME_CURSORRULES_ENDPOINT)
_AWESOME_CURSORRULES_IMPORT_ERROR = None if _AWESOME_CURSORRULES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PatrickJS/awesome-cursorrules adapter"
)


_logger = logging.getLogger("oktimas.awesome_cursorrules")


def is_awesome_cursorrules_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_CURSORRULES_AVAILABLE


def awesome_cursorrules_memory_add(text: str, namespace: str = "awesome_cursorrules") -> str:
    """Store a note in the OKTIMAS memory layer under the PatrickJS/awesome-cursorrules namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_cursorrules_memory_search(query: str, namespace: str = "awesome_cursorrules", k: int = 3) -> list:
    """Search OKTIMAS memory for PatrickJS/awesome-cursorrules notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_cursorrules_get_info() -> dict:
    """Return PatrickJS/awesome-cursorrules integration info for discovery/registry."""
    return {
        "name": "PatrickJS/awesome-cursorrules",
        "repo": "https://github.com/PatrickJS/awesome-cursorrules",
        "license": "CC0-1.0",
        "kind": "adapter",
        "available": _AWESOME_CURSORRULES_AVAILABLE,
        "load_error": _AWESOME_CURSORRULES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_cursorrules_available",
            "awesome_cursorrules_memory_add",
            "awesome_cursorrules_memory_search",
        ],
    }


__all__ = [
    "is_awesome_cursorrules_available",
    "awesome_cursorrules_memory_add",
    "awesome_cursorrules_memory_search",
    "awesome_cursorrules_get_info",
]

if _AWESOME_CURSORRULES_AVAILABLE:
    _logger.info("PatrickJS/awesome-cursorrules adapter configured")
else:
    _logger.debug("PatrickJS/awesome-cursorrules adapter not configured")
