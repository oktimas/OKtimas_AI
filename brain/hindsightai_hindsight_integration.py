"""hindsight integration for OKTIMAS.

hindsight (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hindsightai/hindsight

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HINDSIGHTAI_HINDSIGHT_URL',)
_HINDSIGHTAI_HINDSIGHT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HINDSIGHTAI_HINDSIGHT_ENDPOINT = _val
        break
_HINDSIGHTAI_HINDSIGHT_AVAILABLE = bool(_HINDSIGHTAI_HINDSIGHT_ENDPOINT)
_HINDSIGHTAI_HINDSIGHT_IMPORT_ERROR = None if _HINDSIGHTAI_HINDSIGHT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hindsight adapter"
)


_logger = logging.getLogger("oktimas.hindsightai_hindsight")


def is_hindsightai_hindsight_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HINDSIGHTAI_HINDSIGHT_AVAILABLE


def hindsightai_hindsight_memory_add(text: str, namespace: str = "hindsightai_hindsight") -> str:
    """Store a note in the OKTIMAS memory layer under the hindsight namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hindsightai_hindsight_memory_search(query: str, namespace: str = "hindsightai_hindsight", k: int = 3) -> list:
    """Search OKTIMAS memory for hindsight notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hindsightai_hindsight_get_info() -> dict:
    """Return hindsight integration info for discovery/registry."""
    return {
        "name": "hindsight",
        "repo": "https://github.com/hindsightai/hindsight",
        "license": "MIT",
        "kind": "adapter",
        "available": _HINDSIGHTAI_HINDSIGHT_AVAILABLE,
        "load_error": _HINDSIGHTAI_HINDSIGHT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hindsightai_hindsight_available",
            "hindsightai_hindsight_memory_add",
            "hindsightai_hindsight_memory_search",
        ],
    }


__all__ = [
    "is_hindsightai_hindsight_available",
    "hindsightai_hindsight_memory_add",
    "hindsightai_hindsight_memory_search",
    "hindsightai_hindsight_get_info",
]

if _HINDSIGHTAI_HINDSIGHT_AVAILABLE:
    _logger.info("hindsight adapter configured")
else:
    _logger.debug("hindsight adapter not configured")
