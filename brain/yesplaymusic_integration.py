"""YesPlayMusic integration for OKTIMAS.

YesPlayMusic (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qier222/yesplaymusic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YESPLAYMUSIC_URL',)
_YESPLAYMUSIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YESPLAYMUSIC_ENDPOINT = _val
        break
_YESPLAYMUSIC_AVAILABLE = bool(_YESPLAYMUSIC_ENDPOINT)
_YESPLAYMUSIC_IMPORT_ERROR = None if _YESPLAYMUSIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the YesPlayMusic adapter"
)


_logger = logging.getLogger("oktimas.yesplaymusic")


def is_yesplaymusic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YESPLAYMUSIC_AVAILABLE


def yesplaymusic_memory_add(text: str, namespace: str = "yesplaymusic") -> str:
    """Store a note in the OKTIMAS memory layer under the YesPlayMusic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yesplaymusic_memory_search(query: str, namespace: str = "yesplaymusic", k: int = 3) -> list:
    """Search OKTIMAS memory for YesPlayMusic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yesplaymusic_get_info() -> dict:
    """Return YesPlayMusic integration info for discovery/registry."""
    return {
        "name": "YesPlayMusic",
        "repo": "https://github.com/qier222/yesplaymusic",
        "license": "unverified",
        "kind": "adapter",
        "available": _YESPLAYMUSIC_AVAILABLE,
        "load_error": _YESPLAYMUSIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yesplaymusic_available",
            "yesplaymusic_memory_add",
            "yesplaymusic_memory_search",
        ],
    }


__all__ = [
    "is_yesplaymusic_available",
    "yesplaymusic_memory_add",
    "yesplaymusic_memory_search",
    "yesplaymusic_get_info",
]

if _YESPLAYMUSIC_AVAILABLE:
    _logger.info("YesPlayMusic adapter configured")
else:
    _logger.debug("YesPlayMusic adapter not configured")
