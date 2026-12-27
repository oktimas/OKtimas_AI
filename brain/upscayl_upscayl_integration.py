"""upscayl/upscayl integration for OKTIMAS.

upscayl/upscayl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/upscayl/upscayl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UPSCAYL_UPSCAYL_URL',)
_UPSCAYL_UPSCAYL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UPSCAYL_UPSCAYL_ENDPOINT = _val
        break
_UPSCAYL_UPSCAYL_AVAILABLE = bool(_UPSCAYL_UPSCAYL_ENDPOINT)
_UPSCAYL_UPSCAYL_IMPORT_ERROR = None if _UPSCAYL_UPSCAYL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the upscayl/upscayl adapter"
)


_logger = logging.getLogger("oktimas.upscayl_upscayl")


def is_upscayl_upscayl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UPSCAYL_UPSCAYL_AVAILABLE


def upscayl_upscayl_memory_add(text: str, namespace: str = "upscayl_upscayl") -> str:
    """Store a note in the OKTIMAS memory layer under the upscayl/upscayl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def upscayl_upscayl_memory_search(query: str, namespace: str = "upscayl_upscayl", k: int = 3) -> list:
    """Search OKTIMAS memory for upscayl/upscayl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def upscayl_upscayl_get_info() -> dict:
    """Return upscayl/upscayl integration info for discovery/registry."""
    return {
        "name": "upscayl/upscayl",
        "repo": "https://github.com/upscayl/upscayl",
        "license": "unverified",
        "kind": "adapter",
        "available": _UPSCAYL_UPSCAYL_AVAILABLE,
        "load_error": _UPSCAYL_UPSCAYL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_upscayl_upscayl_available",
            "upscayl_upscayl_memory_add",
            "upscayl_upscayl_memory_search",
        ],
    }


__all__ = [
    "is_upscayl_upscayl_available",
    "upscayl_upscayl_memory_add",
    "upscayl_upscayl_memory_search",
    "upscayl_upscayl_get_info",
]

if _UPSCAYL_UPSCAYL_AVAILABLE:
    _logger.info("upscayl/upscayl adapter configured")
else:
    _logger.debug("upscayl/upscayl adapter not configured")
