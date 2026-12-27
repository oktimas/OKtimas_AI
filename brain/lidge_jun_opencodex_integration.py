"""opencodex integration for OKTIMAS.

opencodex (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lidge-jun/opencodex

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIDGE_JUN_OPENCODEX_URL',)
_LIDGE_JUN_OPENCODEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIDGE_JUN_OPENCODEX_ENDPOINT = _val
        break
_LIDGE_JUN_OPENCODEX_AVAILABLE = bool(_LIDGE_JUN_OPENCODEX_ENDPOINT)
_LIDGE_JUN_OPENCODEX_IMPORT_ERROR = None if _LIDGE_JUN_OPENCODEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencodex adapter"
)


_logger = logging.getLogger("oktimas.lidge_jun_opencodex")


def is_lidge_jun_opencodex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIDGE_JUN_OPENCODEX_AVAILABLE


def lidge_jun_opencodex_memory_add(text: str, namespace: str = "lidge_jun_opencodex") -> str:
    """Store a note in the OKTIMAS memory layer under the opencodex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lidge_jun_opencodex_memory_search(query: str, namespace: str = "lidge_jun_opencodex", k: int = 3) -> list:
    """Search OKTIMAS memory for opencodex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lidge_jun_opencodex_get_info() -> dict:
    """Return opencodex integration info for discovery/registry."""
    return {
        "name": "opencodex",
        "repo": "https://github.com/lidge-jun/opencodex",
        "license": "MIT",
        "kind": "adapter",
        "available": _LIDGE_JUN_OPENCODEX_AVAILABLE,
        "load_error": _LIDGE_JUN_OPENCODEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lidge_jun_opencodex_available",
            "lidge_jun_opencodex_memory_add",
            "lidge_jun_opencodex_memory_search",
        ],
    }


__all__ = [
    "is_lidge_jun_opencodex_available",
    "lidge_jun_opencodex_memory_add",
    "lidge_jun_opencodex_memory_search",
    "lidge_jun_opencodex_get_info",
]

if _LIDGE_JUN_OPENCODEX_AVAILABLE:
    _logger.info("opencodex adapter configured")
else:
    _logger.debug("opencodex adapter not configured")
