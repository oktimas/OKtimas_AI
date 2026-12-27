"""JavaGuide integration for OKTIMAS.

JavaGuide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snailclimb/javaguide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JAVAGUIDE_URL',)
_JAVAGUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JAVAGUIDE_ENDPOINT = _val
        break
_JAVAGUIDE_AVAILABLE = bool(_JAVAGUIDE_ENDPOINT)
_JAVAGUIDE_IMPORT_ERROR = None if _JAVAGUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the JavaGuide adapter"
)


_logger = logging.getLogger("oktimas.javaguide")


def is_javaguide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JAVAGUIDE_AVAILABLE


def javaguide_memory_add(text: str, namespace: str = "javaguide") -> str:
    """Store a note in the OKTIMAS memory layer under the JavaGuide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def javaguide_memory_search(query: str, namespace: str = "javaguide", k: int = 3) -> list:
    """Search OKTIMAS memory for JavaGuide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def javaguide_get_info() -> dict:
    """Return JavaGuide integration info for discovery/registry."""
    return {
        "name": "JavaGuide",
        "repo": "https://github.com/snailclimb/javaguide",
        "license": "unverified",
        "kind": "adapter",
        "available": _JAVAGUIDE_AVAILABLE,
        "load_error": _JAVAGUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_javaguide_available",
            "javaguide_memory_add",
            "javaguide_memory_search",
        ],
    }


__all__ = [
    "is_javaguide_available",
    "javaguide_memory_add",
    "javaguide_memory_search",
    "javaguide_get_info",
]

if _JAVAGUIDE_AVAILABLE:
    _logger.info("JavaGuide adapter configured")
else:
    _logger.debug("JavaGuide adapter not configured")
