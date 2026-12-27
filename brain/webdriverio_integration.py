"""WebdriverIO integration for OKTIMAS.

WebdriverIO (unverified) [54] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/webdriverio/webdriverio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBDRIVERIO_URL',)
_WEBDRIVERIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBDRIVERIO_ENDPOINT = _val
        break
_WEBDRIVERIO_AVAILABLE = bool(_WEBDRIVERIO_ENDPOINT)
_WEBDRIVERIO_IMPORT_ERROR = None if _WEBDRIVERIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WebdriverIO adapter"
)


_logger = logging.getLogger("oktimas.webdriverio")


def is_webdriverio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBDRIVERIO_AVAILABLE


def webdriverio_memory_add(text: str, namespace: str = "webdriverio") -> str:
    """Store a note in the OKTIMAS memory layer under the WebdriverIO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webdriverio_memory_search(query: str, namespace: str = "webdriverio", k: int = 3) -> list:
    """Search OKTIMAS memory for WebdriverIO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webdriverio_get_info() -> dict:
    """Return WebdriverIO integration info for discovery/registry."""
    return {
        "name": "WebdriverIO",
        "repo": "https://github.com/webdriverio/webdriverio",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBDRIVERIO_AVAILABLE,
        "load_error": _WEBDRIVERIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webdriverio_available",
            "webdriverio_memory_add",
            "webdriverio_memory_search",
        ],
    }


__all__ = [
    "is_webdriverio_available",
    "webdriverio_memory_add",
    "webdriverio_memory_search",
    "webdriverio_get_info",
]

if _WEBDRIVERIO_AVAILABLE:
    _logger.info("WebdriverIO adapter configured")
else:
    _logger.debug("WebdriverIO adapter not configured")
