"""WebVoyager integration for OKTIMAS.

WebVoyager (Apache-2.0) [B205] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MinorJerry/WebVoyager

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBVOYAGER_DIR',)
_WEBVOYAGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBVOYAGER_ENDPOINT = _val
        break
_WEBVOYAGER_AVAILABLE = bool(_WEBVOYAGER_ENDPOINT)
_WEBVOYAGER_IMPORT_ERROR = None if _WEBVOYAGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WebVoyager adapter"
)


_logger = logging.getLogger("oktimas.webvoyager")


def is_webvoyager_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBVOYAGER_AVAILABLE


def webvoyager_memory_add(text: str, namespace: str = "webvoyager") -> str:
    """Store a note in the OKTIMAS memory layer under the WebVoyager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webvoyager_memory_search(query: str, namespace: str = "webvoyager", k: int = 3) -> list:
    """Search OKTIMAS memory for WebVoyager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webvoyager_get_info() -> dict:
    """Return WebVoyager integration info for discovery/registry."""
    return {
        "name": "WebVoyager",
        "repo": "https://github.com/MinorJerry/WebVoyager",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _WEBVOYAGER_AVAILABLE,
        "load_error": _WEBVOYAGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webvoyager_available",
            "webvoyager_memory_add",
            "webvoyager_memory_search",
        ],
    }


__all__ = [
    "is_webvoyager_available",
    "webvoyager_memory_add",
    "webvoyager_memory_search",
    "webvoyager_get_info",
]

if _WEBVOYAGER_AVAILABLE:
    _logger.info("WebVoyager adapter configured")
else:
    _logger.debug("WebVoyager adapter not configured")
