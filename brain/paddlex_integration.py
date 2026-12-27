"""PaddleX integration for OKTIMAS.

PaddleX (unverified) [178] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PaddlePaddle/PaddleX

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PADDLEX_URL',)
_PADDLEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PADDLEX_ENDPOINT = _val
        break
_PADDLEX_AVAILABLE = bool(_PADDLEX_ENDPOINT)
_PADDLEX_IMPORT_ERROR = None if _PADDLEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PaddleX adapter"
)


_logger = logging.getLogger("oktimas.paddlex")


def is_paddlex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PADDLEX_AVAILABLE


def paddlex_memory_add(text: str, namespace: str = "paddlex") -> str:
    """Store a note in the OKTIMAS memory layer under the PaddleX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paddlex_memory_search(query: str, namespace: str = "paddlex", k: int = 3) -> list:
    """Search OKTIMAS memory for PaddleX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paddlex_get_info() -> dict:
    """Return PaddleX integration info for discovery/registry."""
    return {
        "name": "PaddleX",
        "repo": "https://github.com/PaddlePaddle/PaddleX",
        "license": "unverified",
        "kind": "adapter",
        "available": _PADDLEX_AVAILABLE,
        "load_error": _PADDLEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paddlex_available",
            "paddlex_memory_add",
            "paddlex_memory_search",
        ],
    }


__all__ = [
    "is_paddlex_available",
    "paddlex_memory_add",
    "paddlex_memory_search",
    "paddlex_get_info",
]

if _PADDLEX_AVAILABLE:
    _logger.info("PaddleX adapter configured")
else:
    _logger.debug("PaddleX adapter not configured")
