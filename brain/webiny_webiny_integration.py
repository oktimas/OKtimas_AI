"""webiny/webiny integration for OKTIMAS.

webiny/webiny (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/webiny/webiny

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBINY_WEBINY_URL',)
_WEBINY_WEBINY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBINY_WEBINY_ENDPOINT = _val
        break
_WEBINY_WEBINY_AVAILABLE = bool(_WEBINY_WEBINY_ENDPOINT)
_WEBINY_WEBINY_IMPORT_ERROR = None if _WEBINY_WEBINY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the webiny/webiny adapter"
)


_logger = logging.getLogger("oktimas.webiny_webiny")


def is_webiny_webiny_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBINY_WEBINY_AVAILABLE


def webiny_webiny_memory_add(text: str, namespace: str = "webiny_webiny") -> str:
    """Store a note in the OKTIMAS memory layer under the webiny/webiny namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webiny_webiny_memory_search(query: str, namespace: str = "webiny_webiny", k: int = 3) -> list:
    """Search OKTIMAS memory for webiny/webiny notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webiny_webiny_get_info() -> dict:
    """Return webiny/webiny integration info for discovery/registry."""
    return {
        "name": "webiny/webiny",
        "repo": "https://github.com/webiny/webiny",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBINY_WEBINY_AVAILABLE,
        "load_error": _WEBINY_WEBINY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webiny_webiny_available",
            "webiny_webiny_memory_add",
            "webiny_webiny_memory_search",
        ],
    }


__all__ = [
    "is_webiny_webiny_available",
    "webiny_webiny_memory_add",
    "webiny_webiny_memory_search",
    "webiny_webiny_get_info",
]

if _WEBINY_WEBINY_AVAILABLE:
    _logger.info("webiny/webiny adapter configured")
else:
    _logger.debug("webiny/webiny adapter not configured")
