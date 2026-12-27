"""deep-searcher integration for OKTIMAS.

deep-searcher (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zilliztech/deep-searcher

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZILLIZTECH_DEEP_SEARCHER_URL',)
_ZILLIZTECH_DEEP_SEARCHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZILLIZTECH_DEEP_SEARCHER_ENDPOINT = _val
        break
_ZILLIZTECH_DEEP_SEARCHER_AVAILABLE = bool(_ZILLIZTECH_DEEP_SEARCHER_ENDPOINT)
_ZILLIZTECH_DEEP_SEARCHER_IMPORT_ERROR = None if _ZILLIZTECH_DEEP_SEARCHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deep-searcher adapter"
)


_logger = logging.getLogger("oktimas.zilliztech_deep_searcher")


def is_zilliztech_deep_searcher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZILLIZTECH_DEEP_SEARCHER_AVAILABLE


def zilliztech_deep_searcher_memory_add(text: str, namespace: str = "zilliztech_deep_searcher") -> str:
    """Store a note in the OKTIMAS memory layer under the deep-searcher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zilliztech_deep_searcher_memory_search(query: str, namespace: str = "zilliztech_deep_searcher", k: int = 3) -> list:
    """Search OKTIMAS memory for deep-searcher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zilliztech_deep_searcher_get_info() -> dict:
    """Return deep-searcher integration info for discovery/registry."""
    return {
        "name": "deep-searcher",
        "repo": "https://github.com/zilliztech/deep-searcher",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ZILLIZTECH_DEEP_SEARCHER_AVAILABLE,
        "load_error": _ZILLIZTECH_DEEP_SEARCHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zilliztech_deep_searcher_available",
            "zilliztech_deep_searcher_memory_add",
            "zilliztech_deep_searcher_memory_search",
        ],
    }


__all__ = [
    "is_zilliztech_deep_searcher_available",
    "zilliztech_deep_searcher_memory_add",
    "zilliztech_deep_searcher_memory_search",
    "zilliztech_deep_searcher_get_info",
]

if _ZILLIZTECH_DEEP_SEARCHER_AVAILABLE:
    _logger.info("deep-searcher adapter configured")
else:
    _logger.debug("deep-searcher adapter not configured")
