"""NUKnightLab/TimelineJS3 integration for OKTIMAS.

NUKnightLab/TimelineJS3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NUKnightLab/TimelineJS3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUKNIGHTLAB_TIMELINEJS3_URL',)
_NUKNIGHTLAB_TIMELINEJS3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUKNIGHTLAB_TIMELINEJS3_ENDPOINT = _val
        break
_NUKNIGHTLAB_TIMELINEJS3_AVAILABLE = bool(_NUKNIGHTLAB_TIMELINEJS3_ENDPOINT)
_NUKNIGHTLAB_TIMELINEJS3_IMPORT_ERROR = None if _NUKNIGHTLAB_TIMELINEJS3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NUKnightLab/TimelineJS3 adapter"
)


_logger = logging.getLogger("oktimas.nuknightlab_timelinejs3")


def is_nuknightlab_timelinejs3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUKNIGHTLAB_TIMELINEJS3_AVAILABLE


def nuknightlab_timelinejs3_memory_add(text: str, namespace: str = "nuknightlab_timelinejs3") -> str:
    """Store a note in the OKTIMAS memory layer under the NUKnightLab/TimelineJS3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nuknightlab_timelinejs3_memory_search(query: str, namespace: str = "nuknightlab_timelinejs3", k: int = 3) -> list:
    """Search OKTIMAS memory for NUKnightLab/TimelineJS3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nuknightlab_timelinejs3_get_info() -> dict:
    """Return NUKnightLab/TimelineJS3 integration info for discovery/registry."""
    return {
        "name": "NUKnightLab/TimelineJS3",
        "repo": "https://github.com/NUKnightLab/TimelineJS3",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUKNIGHTLAB_TIMELINEJS3_AVAILABLE,
        "load_error": _NUKNIGHTLAB_TIMELINEJS3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nuknightlab_timelinejs3_available",
            "nuknightlab_timelinejs3_memory_add",
            "nuknightlab_timelinejs3_memory_search",
        ],
    }


__all__ = [
    "is_nuknightlab_timelinejs3_available",
    "nuknightlab_timelinejs3_memory_add",
    "nuknightlab_timelinejs3_memory_search",
    "nuknightlab_timelinejs3_get_info",
]

if _NUKNIGHTLAB_TIMELINEJS3_AVAILABLE:
    _logger.info("NUKnightLab/TimelineJS3 adapter configured")
else:
    _logger.debug("NUKnightLab/TimelineJS3 adapter not configured")
