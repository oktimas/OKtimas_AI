"""lectures integration for OKTIMAS.

lectures (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oxford-cs-deepnlp-2017/lectures

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LECTURES_URL',)
_LECTURES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LECTURES_ENDPOINT = _val
        break
_LECTURES_AVAILABLE = bool(_LECTURES_ENDPOINT)
_LECTURES_IMPORT_ERROR = None if _LECTURES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lectures adapter"
)


_logger = logging.getLogger("oktimas.lectures")


def is_lectures_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LECTURES_AVAILABLE


def lectures_memory_add(text: str, namespace: str = "lectures") -> str:
    """Store a note in the OKTIMAS memory layer under the lectures namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lectures_memory_search(query: str, namespace: str = "lectures", k: int = 3) -> list:
    """Search OKTIMAS memory for lectures notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lectures_get_info() -> dict:
    """Return lectures integration info for discovery/registry."""
    return {
        "name": "lectures",
        "repo": "https://github.com/oxford-cs-deepnlp-2017/lectures",
        "license": "unverified",
        "kind": "adapter",
        "available": _LECTURES_AVAILABLE,
        "load_error": _LECTURES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lectures_available",
            "lectures_memory_add",
            "lectures_memory_search",
        ],
    }


__all__ = [
    "is_lectures_available",
    "lectures_memory_add",
    "lectures_memory_search",
    "lectures_get_info",
]

if _LECTURES_AVAILABLE:
    _logger.info("lectures adapter configured")
else:
    _logger.debug("lectures adapter not configured")
