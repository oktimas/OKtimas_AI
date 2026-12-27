"""jarvis integration for OKTIMAS.

jarvis (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/isair/jarvis

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ISAIR_JARVIS_URL',)
_ISAIR_JARVIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ISAIR_JARVIS_ENDPOINT = _val
        break
_ISAIR_JARVIS_AVAILABLE = bool(_ISAIR_JARVIS_ENDPOINT)
_ISAIR_JARVIS_IMPORT_ERROR = None if _ISAIR_JARVIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jarvis adapter"
)


_logger = logging.getLogger("oktimas.isair_jarvis")


def is_isair_jarvis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ISAIR_JARVIS_AVAILABLE


def isair_jarvis_memory_add(text: str, namespace: str = "isair_jarvis") -> str:
    """Store a note in the OKTIMAS memory layer under the jarvis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def isair_jarvis_memory_search(query: str, namespace: str = "isair_jarvis", k: int = 3) -> list:
    """Search OKTIMAS memory for jarvis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def isair_jarvis_get_info() -> dict:
    """Return jarvis integration info for discovery/registry."""
    return {
        "name": "jarvis",
        "repo": "https://github.com/isair/jarvis",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _ISAIR_JARVIS_AVAILABLE,
        "load_error": _ISAIR_JARVIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_isair_jarvis_available",
            "isair_jarvis_memory_add",
            "isair_jarvis_memory_search",
        ],
    }


__all__ = [
    "is_isair_jarvis_available",
    "isair_jarvis_memory_add",
    "isair_jarvis_memory_search",
    "isair_jarvis_get_info",
]

if _ISAIR_JARVIS_AVAILABLE:
    _logger.info("jarvis adapter configured")
else:
    _logger.debug("jarvis adapter not configured")
