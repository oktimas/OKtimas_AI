"""ClassicPress/ClassicPress integration for OKTIMAS.

ClassicPress/ClassicPress (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ClassicPress/ClassicPress

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLASSICPRESS_CLASSICPRESS_URL',)
_CLASSICPRESS_CLASSICPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLASSICPRESS_CLASSICPRESS_ENDPOINT = _val
        break
_CLASSICPRESS_CLASSICPRESS_AVAILABLE = bool(_CLASSICPRESS_CLASSICPRESS_ENDPOINT)
_CLASSICPRESS_CLASSICPRESS_IMPORT_ERROR = None if _CLASSICPRESS_CLASSICPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ClassicPress/ClassicPress adapter"
)


_logger = logging.getLogger("oktimas.classicpress_classicpress")


def is_classicpress_classicpress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLASSICPRESS_CLASSICPRESS_AVAILABLE


def classicpress_classicpress_memory_add(text: str, namespace: str = "classicpress_classicpress") -> str:
    """Store a note in the OKTIMAS memory layer under the ClassicPress/ClassicPress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def classicpress_classicpress_memory_search(query: str, namespace: str = "classicpress_classicpress", k: int = 3) -> list:
    """Search OKTIMAS memory for ClassicPress/ClassicPress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def classicpress_classicpress_get_info() -> dict:
    """Return ClassicPress/ClassicPress integration info for discovery/registry."""
    return {
        "name": "ClassicPress/ClassicPress",
        "repo": "https://github.com/ClassicPress/ClassicPress",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLASSICPRESS_CLASSICPRESS_AVAILABLE,
        "load_error": _CLASSICPRESS_CLASSICPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_classicpress_classicpress_available",
            "classicpress_classicpress_memory_add",
            "classicpress_classicpress_memory_search",
        ],
    }


__all__ = [
    "is_classicpress_classicpress_available",
    "classicpress_classicpress_memory_add",
    "classicpress_classicpress_memory_search",
    "classicpress_classicpress_get_info",
]

if _CLASSICPRESS_CLASSICPRESS_AVAILABLE:
    _logger.info("ClassicPress/ClassicPress adapter configured")
else:
    _logger.debug("ClassicPress/ClassicPress adapter not configured")
