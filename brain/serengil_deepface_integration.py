"""deepface integration for OKTIMAS.

deepface (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/serengil/deepface

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SERENGIL_DEEPFACE_URL',)
_SERENGIL_DEEPFACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SERENGIL_DEEPFACE_ENDPOINT = _val
        break
_SERENGIL_DEEPFACE_AVAILABLE = bool(_SERENGIL_DEEPFACE_ENDPOINT)
_SERENGIL_DEEPFACE_IMPORT_ERROR = None if _SERENGIL_DEEPFACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deepface adapter"
)


_logger = logging.getLogger("oktimas.serengil_deepface")


def is_serengil_deepface_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SERENGIL_DEEPFACE_AVAILABLE


def serengil_deepface_memory_add(text: str, namespace: str = "serengil_deepface") -> str:
    """Store a note in the OKTIMAS memory layer under the deepface namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def serengil_deepface_memory_search(query: str, namespace: str = "serengil_deepface", k: int = 3) -> list:
    """Search OKTIMAS memory for deepface notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def serengil_deepface_get_info() -> dict:
    """Return deepface integration info for discovery/registry."""
    return {
        "name": "deepface",
        "repo": "https://github.com/serengil/deepface",
        "license": "MIT",
        "kind": "adapter",
        "available": _SERENGIL_DEEPFACE_AVAILABLE,
        "load_error": _SERENGIL_DEEPFACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_serengil_deepface_available",
            "serengil_deepface_memory_add",
            "serengil_deepface_memory_search",
        ],
    }


__all__ = [
    "is_serengil_deepface_available",
    "serengil_deepface_memory_add",
    "serengil_deepface_memory_search",
    "serengil_deepface_get_info",
]

if _SERENGIL_DEEPFACE_AVAILABLE:
    _logger.info("deepface adapter configured")
else:
    _logger.debug("deepface adapter not configured")
