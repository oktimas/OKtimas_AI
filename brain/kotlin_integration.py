"""Kotlin integration for OKTIMAS.

Kotlin (unverified) [527] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JetBrains/kotlin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KOTLIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KOTLIN_ENDPOINT = _val
        break
_KOTLIN_AVAILABLE = bool(_KOTLIN_ENDPOINT)
_KOTLIN_IMPORT_ERROR = None if _KOTLIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kotlin adapter"
)


_logger = logging.getLogger("oktimas.kotlin")


def is_kotlin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KOTLIN_AVAILABLE


def kotlin_memory_add(text: str, namespace: str = "kotlin") -> str:
    """Store a note in the OKTIMAS memory layer under the Kotlin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kotlin_memory_search(query: str, namespace: str = "kotlin", k: int = 3) -> list:
    """Search OKTIMAS memory for Kotlin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kotlin_get_info() -> dict:
    """Return Kotlin integration info for discovery/registry."""
    return {
        "name": "Kotlin",
        "repo": "https://github.com/JetBrains/kotlin",
        "license": "unverified",
        "kind": "adapter",
        "available": _KOTLIN_AVAILABLE,
        "load_error": _KOTLIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kotlin_available",
            "kotlin_memory_add",
            "kotlin_memory_search",
        ],
    }


__all__ = [
    "is_kotlin_available",
    "kotlin_memory_add",
    "kotlin_memory_search",
    "kotlin_get_info",
]

if _KOTLIN_AVAILABLE:
    _logger.info("Kotlin adapter configured")
else:
    _logger.debug("Kotlin adapter not configured")
