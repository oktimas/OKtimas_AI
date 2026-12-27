"""opencodex integration for OKTIMAS.

opencodex (MIT) [18] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lidge-jun/opencodex

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCODEX_URL',)
_OPENCODEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCODEX_ENDPOINT = _val
        break
_OPENCODEX_AVAILABLE = bool(_OPENCODEX_ENDPOINT)
_OPENCODEX_IMPORT_ERROR = None if _OPENCODEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencodex adapter"
)


_logger = logging.getLogger("oktimas.opencodex")


def is_opencodex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCODEX_AVAILABLE


def opencodex_memory_add(text: str, namespace: str = "opencodex") -> str:
    """Store a note in the OKTIMAS memory layer under the opencodex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencodex_memory_search(query: str, namespace: str = "opencodex", k: int = 3) -> list:
    """Search OKTIMAS memory for opencodex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencodex_get_info() -> dict:
    """Return opencodex integration info for discovery/registry."""
    return {
        "name": "opencodex",
        "repo": "https://github.com/lidge-jun/opencodex",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENCODEX_AVAILABLE,
        "load_error": _OPENCODEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencodex_available",
            "opencodex_memory_add",
            "opencodex_memory_search",
        ],
    }


__all__ = [
    "is_opencodex_available",
    "opencodex_memory_add",
    "opencodex_memory_search",
    "opencodex_get_info",
]

if _OPENCODEX_AVAILABLE:
    _logger.info("opencodex adapter configured")
else:
    _logger.debug("opencodex adapter not configured")
