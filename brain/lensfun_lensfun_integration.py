"""lensfun/lensfun integration for OKTIMAS.

lensfun/lensfun (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lensfun/lensfun

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LENSFUN_LENSFUN_URL',)
_LENSFUN_LENSFUN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LENSFUN_LENSFUN_ENDPOINT = _val
        break
_LENSFUN_LENSFUN_AVAILABLE = bool(_LENSFUN_LENSFUN_ENDPOINT)
_LENSFUN_LENSFUN_IMPORT_ERROR = None if _LENSFUN_LENSFUN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lensfun/lensfun adapter"
)


_logger = logging.getLogger("oktimas.lensfun_lensfun")


def is_lensfun_lensfun_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LENSFUN_LENSFUN_AVAILABLE


def lensfun_lensfun_memory_add(text: str, namespace: str = "lensfun_lensfun") -> str:
    """Store a note in the OKTIMAS memory layer under the lensfun/lensfun namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lensfun_lensfun_memory_search(query: str, namespace: str = "lensfun_lensfun", k: int = 3) -> list:
    """Search OKTIMAS memory for lensfun/lensfun notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lensfun_lensfun_get_info() -> dict:
    """Return lensfun/lensfun integration info for discovery/registry."""
    return {
        "name": "lensfun/lensfun",
        "repo": "https://github.com/lensfun/lensfun",
        "license": "unverified",
        "kind": "adapter",
        "available": _LENSFUN_LENSFUN_AVAILABLE,
        "load_error": _LENSFUN_LENSFUN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lensfun_lensfun_available",
            "lensfun_lensfun_memory_add",
            "lensfun_lensfun_memory_search",
        ],
    }


__all__ = [
    "is_lensfun_lensfun_available",
    "lensfun_lensfun_memory_add",
    "lensfun_lensfun_memory_search",
    "lensfun_lensfun_get_info",
]

if _LENSFUN_LENSFUN_AVAILABLE:
    _logger.info("lensfun/lensfun adapter configured")
else:
    _logger.debug("lensfun/lensfun adapter not configured")
