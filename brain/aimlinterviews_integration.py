"""AIMLInterviews integration for OKTIMAS.

AIMLInterviews (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alirezadir/aimlinterviews

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIMLINTERVIEWS_URL',)
_AIMLINTERVIEWS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIMLINTERVIEWS_ENDPOINT = _val
        break
_AIMLINTERVIEWS_AVAILABLE = bool(_AIMLINTERVIEWS_ENDPOINT)
_AIMLINTERVIEWS_IMPORT_ERROR = None if _AIMLINTERVIEWS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AIMLInterviews adapter"
)


_logger = logging.getLogger("oktimas.aimlinterviews")


def is_aimlinterviews_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIMLINTERVIEWS_AVAILABLE


def aimlinterviews_memory_add(text: str, namespace: str = "aimlinterviews") -> str:
    """Store a note in the OKTIMAS memory layer under the AIMLInterviews namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aimlinterviews_memory_search(query: str, namespace: str = "aimlinterviews", k: int = 3) -> list:
    """Search OKTIMAS memory for AIMLInterviews notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aimlinterviews_get_info() -> dict:
    """Return AIMLInterviews integration info for discovery/registry."""
    return {
        "name": "AIMLInterviews",
        "repo": "https://github.com/alirezadir/aimlinterviews",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIMLINTERVIEWS_AVAILABLE,
        "load_error": _AIMLINTERVIEWS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aimlinterviews_available",
            "aimlinterviews_memory_add",
            "aimlinterviews_memory_search",
        ],
    }


__all__ = [
    "is_aimlinterviews_available",
    "aimlinterviews_memory_add",
    "aimlinterviews_memory_search",
    "aimlinterviews_get_info",
]

if _AIMLINTERVIEWS_AVAILABLE:
    _logger.info("AIMLInterviews adapter configured")
else:
    _logger.debug("AIMLInterviews adapter not configured")
