"""ag2 integration for OKTIMAS.

ag2 (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ag2ai/ag2

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AG2AI_AG2_URL',)
_AG2AI_AG2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AG2AI_AG2_ENDPOINT = _val
        break
_AG2AI_AG2_AVAILABLE = bool(_AG2AI_AG2_ENDPOINT)
_AG2AI_AG2_IMPORT_ERROR = None if _AG2AI_AG2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ag2 adapter"
)


_logger = logging.getLogger("oktimas.ag2ai_ag2")


def is_ag2ai_ag2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AG2AI_AG2_AVAILABLE


def ag2ai_ag2_memory_add(text: str, namespace: str = "ag2ai_ag2") -> str:
    """Store a note in the OKTIMAS memory layer under the ag2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ag2ai_ag2_memory_search(query: str, namespace: str = "ag2ai_ag2", k: int = 3) -> list:
    """Search OKTIMAS memory for ag2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ag2ai_ag2_get_info() -> dict:
    """Return ag2 integration info for discovery/registry."""
    return {
        "name": "ag2",
        "repo": "https://github.com/ag2ai/ag2",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AG2AI_AG2_AVAILABLE,
        "load_error": _AG2AI_AG2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ag2ai_ag2_available",
            "ag2ai_ag2_memory_add",
            "ag2ai_ag2_memory_search",
        ],
    }


__all__ = [
    "is_ag2ai_ag2_available",
    "ag2ai_ag2_memory_add",
    "ag2ai_ag2_memory_search",
    "ag2ai_ag2_get_info",
]

if _AG2AI_AG2_AVAILABLE:
    _logger.info("ag2 adapter configured")
else:
    _logger.debug("ag2 adapter not configured")
