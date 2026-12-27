"""HiDream-I1 integration for OKTIMAS.

HiDream-I1 (unverified) [569] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HiDream-ai/HiDream-I1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIDREAM_I1_URL',)
_HIDREAM_I1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIDREAM_I1_ENDPOINT = _val
        break
_HIDREAM_I1_AVAILABLE = bool(_HIDREAM_I1_ENDPOINT)
_HIDREAM_I1_IMPORT_ERROR = None if _HIDREAM_I1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HiDream-I1 adapter"
)


_logger = logging.getLogger("oktimas.hidream_i1")


def is_hidream_i1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIDREAM_I1_AVAILABLE


def hidream_i1_memory_add(text: str, namespace: str = "hidream_i1") -> str:
    """Store a note in the OKTIMAS memory layer under the HiDream-I1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hidream_i1_memory_search(query: str, namespace: str = "hidream_i1", k: int = 3) -> list:
    """Search OKTIMAS memory for HiDream-I1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hidream_i1_get_info() -> dict:
    """Return HiDream-I1 integration info for discovery/registry."""
    return {
        "name": "HiDream-I1",
        "repo": "https://github.com/HiDream-ai/HiDream-I1",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIDREAM_I1_AVAILABLE,
        "load_error": _HIDREAM_I1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hidream_i1_available",
            "hidream_i1_memory_add",
            "hidream_i1_memory_search",
        ],
    }


__all__ = [
    "is_hidream_i1_available",
    "hidream_i1_memory_add",
    "hidream_i1_memory_search",
    "hidream_i1_get_info",
]

if _HIDREAM_I1_AVAILABLE:
    _logger.info("HiDream-I1 adapter configured")
else:
    _logger.debug("HiDream-I1 adapter not configured")
