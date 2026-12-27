"""RuView integration for OKTIMAS.

RuView (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ruvnet/RuView

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUVIEW_URL',)
_RUVIEW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUVIEW_ENDPOINT = _val
        break
_RUVIEW_AVAILABLE = bool(_RUVIEW_ENDPOINT)
_RUVIEW_IMPORT_ERROR = None if _RUVIEW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RuView adapter"
)


_logger = logging.getLogger("oktimas.ruview")


def is_ruview_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUVIEW_AVAILABLE


def ruview_memory_add(text: str, namespace: str = "ruview") -> str:
    """Store a note in the OKTIMAS memory layer under the RuView namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ruview_memory_search(query: str, namespace: str = "ruview", k: int = 3) -> list:
    """Search OKTIMAS memory for RuView notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ruview_get_info() -> dict:
    """Return RuView integration info for discovery/registry."""
    return {
        "name": "RuView",
        "repo": "https://github.com/ruvnet/RuView",
        "license": "unverified",
        "kind": "adapter",
        "available": _RUVIEW_AVAILABLE,
        "load_error": _RUVIEW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ruview_available",
            "ruview_memory_add",
            "ruview_memory_search",
        ],
    }


__all__ = [
    "is_ruview_available",
    "ruview_memory_add",
    "ruview_memory_search",
    "ruview_get_info",
]

if _RUVIEW_AVAILABLE:
    _logger.info("RuView adapter configured")
else:
    _logger.debug("RuView adapter not configured")
