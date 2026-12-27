"""Friday integration for OKTIMAS.

Friday (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thesongzhu/friday

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THESONGZHU_FRIDAY_URL',)
_THESONGZHU_FRIDAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THESONGZHU_FRIDAY_ENDPOINT = _val
        break
_THESONGZHU_FRIDAY_AVAILABLE = bool(_THESONGZHU_FRIDAY_ENDPOINT)
_THESONGZHU_FRIDAY_IMPORT_ERROR = None if _THESONGZHU_FRIDAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Friday adapter"
)


_logger = logging.getLogger("oktimas.thesongzhu_friday")


def is_thesongzhu_friday_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THESONGZHU_FRIDAY_AVAILABLE


def thesongzhu_friday_memory_add(text: str, namespace: str = "thesongzhu_friday") -> str:
    """Store a note in the OKTIMAS memory layer under the Friday namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thesongzhu_friday_memory_search(query: str, namespace: str = "thesongzhu_friday", k: int = 3) -> list:
    """Search OKTIMAS memory for Friday notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thesongzhu_friday_get_info() -> dict:
    """Return Friday integration info for discovery/registry."""
    return {
        "name": "Friday",
        "repo": "https://github.com/thesongzhu/friday",
        "license": "MIT",
        "kind": "adapter",
        "available": _THESONGZHU_FRIDAY_AVAILABLE,
        "load_error": _THESONGZHU_FRIDAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thesongzhu_friday_available",
            "thesongzhu_friday_memory_add",
            "thesongzhu_friday_memory_search",
        ],
    }


__all__ = [
    "is_thesongzhu_friday_available",
    "thesongzhu_friday_memory_add",
    "thesongzhu_friday_memory_search",
    "thesongzhu_friday_get_info",
]

if _THESONGZHU_FRIDAY_AVAILABLE:
    _logger.info("Friday adapter configured")
else:
    _logger.debug("Friday adapter not configured")
