"""MM-EUREKA integration for OKTIMAS.

MM-EUREKA (unverified) [109] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ModalMinds/MM-EUREKA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MM_EUREKA_URL',)
_MM_EUREKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MM_EUREKA_ENDPOINT = _val
        break
_MM_EUREKA_AVAILABLE = bool(_MM_EUREKA_ENDPOINT)
_MM_EUREKA_IMPORT_ERROR = None if _MM_EUREKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MM-EUREKA adapter"
)


_logger = logging.getLogger("oktimas.mm_eureka")


def is_mm_eureka_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MM_EUREKA_AVAILABLE


def mm_eureka_memory_add(text: str, namespace: str = "mm_eureka") -> str:
    """Store a note in the OKTIMAS memory layer under the MM-EUREKA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mm_eureka_memory_search(query: str, namespace: str = "mm_eureka", k: int = 3) -> list:
    """Search OKTIMAS memory for MM-EUREKA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mm_eureka_get_info() -> dict:
    """Return MM-EUREKA integration info for discovery/registry."""
    return {
        "name": "MM-EUREKA",
        "repo": "https://github.com/ModalMinds/MM-EUREKA",
        "license": "unverified",
        "kind": "adapter",
        "available": _MM_EUREKA_AVAILABLE,
        "load_error": _MM_EUREKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mm_eureka_available",
            "mm_eureka_memory_add",
            "mm_eureka_memory_search",
        ],
    }


__all__ = [
    "is_mm_eureka_available",
    "mm_eureka_memory_add",
    "mm_eureka_memory_search",
    "mm_eureka_get_info",
]

if _MM_EUREKA_AVAILABLE:
    _logger.info("MM-EUREKA adapter configured")
else:
    _logger.debug("MM-EUREKA adapter not configured")
