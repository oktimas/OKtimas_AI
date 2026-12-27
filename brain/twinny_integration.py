"""twinny integration for OKTIMAS.

twinny (MIT) [95] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/twinnydotdev/twinny

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TWINNY_URL',)
_TWINNY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TWINNY_ENDPOINT = _val
        break
_TWINNY_AVAILABLE = bool(_TWINNY_ENDPOINT)
_TWINNY_IMPORT_ERROR = None if _TWINNY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the twinny adapter"
)


_logger = logging.getLogger("oktimas.twinny")


def is_twinny_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TWINNY_AVAILABLE


def twinny_memory_add(text: str, namespace: str = "twinny") -> str:
    """Store a note in the OKTIMAS memory layer under the twinny namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def twinny_memory_search(query: str, namespace: str = "twinny", k: int = 3) -> list:
    """Search OKTIMAS memory for twinny notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def twinny_get_info() -> dict:
    """Return twinny integration info for discovery/registry."""
    return {
        "name": "twinny",
        "repo": "https://github.com/twinnydotdev/twinny",
        "license": "MIT",
        "kind": "adapter",
        "available": _TWINNY_AVAILABLE,
        "load_error": _TWINNY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_twinny_available",
            "twinny_memory_add",
            "twinny_memory_search",
        ],
    }


__all__ = [
    "is_twinny_available",
    "twinny_memory_add",
    "twinny_memory_search",
    "twinny_get_info",
]

if _TWINNY_AVAILABLE:
    _logger.info("twinny adapter configured")
else:
    _logger.debug("twinny adapter not configured")
