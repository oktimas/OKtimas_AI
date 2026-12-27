"""ytti/oxidized integration for OKTIMAS.

ytti/oxidized (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ytti/oxidized

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YTTI_OXIDIZED_URL',)
_YTTI_OXIDIZED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YTTI_OXIDIZED_ENDPOINT = _val
        break
_YTTI_OXIDIZED_AVAILABLE = bool(_YTTI_OXIDIZED_ENDPOINT)
_YTTI_OXIDIZED_IMPORT_ERROR = None if _YTTI_OXIDIZED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ytti/oxidized adapter"
)


_logger = logging.getLogger("oktimas.ytti_oxidized")


def is_ytti_oxidized_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YTTI_OXIDIZED_AVAILABLE


def ytti_oxidized_memory_add(text: str, namespace: str = "ytti_oxidized") -> str:
    """Store a note in the OKTIMAS memory layer under the ytti/oxidized namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ytti_oxidized_memory_search(query: str, namespace: str = "ytti_oxidized", k: int = 3) -> list:
    """Search OKTIMAS memory for ytti/oxidized notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ytti_oxidized_get_info() -> dict:
    """Return ytti/oxidized integration info for discovery/registry."""
    return {
        "name": "ytti/oxidized",
        "repo": "https://github.com/ytti/oxidized",
        "license": "unverified",
        "kind": "adapter",
        "available": _YTTI_OXIDIZED_AVAILABLE,
        "load_error": _YTTI_OXIDIZED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ytti_oxidized_available",
            "ytti_oxidized_memory_add",
            "ytti_oxidized_memory_search",
        ],
    }


__all__ = [
    "is_ytti_oxidized_available",
    "ytti_oxidized_memory_add",
    "ytti_oxidized_memory_search",
    "ytti_oxidized_get_info",
]

if _YTTI_OXIDIZED_AVAILABLE:
    _logger.info("ytti/oxidized adapter configured")
else:
    _logger.debug("ytti/oxidized adapter not configured")
