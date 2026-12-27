"""watermarks-remover integration for OKTIMAS.

watermarks-remover (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/guillaumemeyer/watermarks-remover

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WATERMARKS_REMOVER_URL',)
_WATERMARKS_REMOVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WATERMARKS_REMOVER_ENDPOINT = _val
        break
_WATERMARKS_REMOVER_AVAILABLE = bool(_WATERMARKS_REMOVER_ENDPOINT)
_WATERMARKS_REMOVER_IMPORT_ERROR = None if _WATERMARKS_REMOVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the watermarks-remover adapter"
)


_logger = logging.getLogger("oktimas.watermarks_remover")


def is_watermarks_remover_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WATERMARKS_REMOVER_AVAILABLE


def watermarks_remover_memory_add(text: str, namespace: str = "watermarks_remover") -> str:
    """Store a note in the OKTIMAS memory layer under the watermarks-remover namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def watermarks_remover_memory_search(query: str, namespace: str = "watermarks_remover", k: int = 3) -> list:
    """Search OKTIMAS memory for watermarks-remover notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def watermarks_remover_get_info() -> dict:
    """Return watermarks-remover integration info for discovery/registry."""
    return {
        "name": "watermarks-remover",
        "repo": "https://github.com/guillaumemeyer/watermarks-remover",
        "license": "unverified",
        "kind": "adapter",
        "available": _WATERMARKS_REMOVER_AVAILABLE,
        "load_error": _WATERMARKS_REMOVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_watermarks_remover_available",
            "watermarks_remover_memory_add",
            "watermarks_remover_memory_search",
        ],
    }


__all__ = [
    "is_watermarks_remover_available",
    "watermarks_remover_memory_add",
    "watermarks_remover_memory_search",
    "watermarks_remover_get_info",
]

if _WATERMARKS_REMOVER_AVAILABLE:
    _logger.info("watermarks-remover adapter configured")
else:
    _logger.debug("watermarks-remover adapter not configured")
