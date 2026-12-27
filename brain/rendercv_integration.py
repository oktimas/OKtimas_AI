"""RenderCV integration for OKTIMAS.

RenderCV (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rendercv/rendercv

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RENDERCV_URL',)
_RENDERCV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RENDERCV_ENDPOINT = _val
        break
_RENDERCV_AVAILABLE = bool(_RENDERCV_ENDPOINT)
_RENDERCV_IMPORT_ERROR = None if _RENDERCV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RenderCV adapter"
)


_logger = logging.getLogger("oktimas.rendercv")


def is_rendercv_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RENDERCV_AVAILABLE


def rendercv_memory_add(text: str, namespace: str = "rendercv") -> str:
    """Store a note in the OKTIMAS memory layer under the RenderCV namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rendercv_memory_search(query: str, namespace: str = "rendercv", k: int = 3) -> list:
    """Search OKTIMAS memory for RenderCV notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rendercv_get_info() -> dict:
    """Return RenderCV integration info for discovery/registry."""
    return {
        "name": "RenderCV",
        "repo": "https://github.com/rendercv/rendercv",
        "license": "unverified",
        "kind": "adapter",
        "available": _RENDERCV_AVAILABLE,
        "load_error": _RENDERCV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rendercv_available",
            "rendercv_memory_add",
            "rendercv_memory_search",
        ],
    }


__all__ = [
    "is_rendercv_available",
    "rendercv_memory_add",
    "rendercv_memory_search",
    "rendercv_get_info",
]

if _RENDERCV_AVAILABLE:
    _logger.info("RenderCV adapter configured")
else:
    _logger.debug("RenderCV adapter not configured")
