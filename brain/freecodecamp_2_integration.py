"""freeCodeCamp integration for OKTIMAS.

freeCodeCamp (unverified) [1321] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freeCodeCamp/freeCodeCamp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FREECODECAMP_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREECODECAMP_2_ENDPOINT = _val
        break
_FREECODECAMP_2_AVAILABLE = bool(_FREECODECAMP_2_ENDPOINT)
_FREECODECAMP_2_IMPORT_ERROR = None if _FREECODECAMP_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the freeCodeCamp adapter"
)


_logger = logging.getLogger("oktimas.freecodecamp_2")


def is_freecodecamp_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREECODECAMP_2_AVAILABLE


def freecodecamp_2_memory_add(text: str, namespace: str = "freecodecamp_2") -> str:
    """Store a note in the OKTIMAS memory layer under the freeCodeCamp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freecodecamp_2_memory_search(query: str, namespace: str = "freecodecamp_2", k: int = 3) -> list:
    """Search OKTIMAS memory for freeCodeCamp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freecodecamp_2_get_info() -> dict:
    """Return freeCodeCamp integration info for discovery/registry."""
    return {
        "name": "freeCodeCamp",
        "repo": "https://github.com/freeCodeCamp/freeCodeCamp",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREECODECAMP_2_AVAILABLE,
        "load_error": _FREECODECAMP_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freecodecamp_2_available",
            "freecodecamp_2_memory_add",
            "freecodecamp_2_memory_search",
        ],
    }


__all__ = [
    "is_freecodecamp_2_available",
    "freecodecamp_2_memory_add",
    "freecodecamp_2_memory_search",
    "freecodecamp_2_get_info",
]

if _FREECODECAMP_2_AVAILABLE:
    _logger.info("freeCodeCamp adapter configured")
else:
    _logger.debug("freeCodeCamp adapter not configured")
