"""WebRL integration for OKTIMAS.

WebRL (unverified) [17] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/THUDM/WebRL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBRL_URL',)
_WEBRL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBRL_ENDPOINT = _val
        break
_WEBRL_AVAILABLE = bool(_WEBRL_ENDPOINT)
_WEBRL_IMPORT_ERROR = None if _WEBRL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WebRL adapter"
)


_logger = logging.getLogger("oktimas.webrl")


def is_webrl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBRL_AVAILABLE


def webrl_memory_add(text: str, namespace: str = "webrl") -> str:
    """Store a note in the OKTIMAS memory layer under the WebRL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webrl_memory_search(query: str, namespace: str = "webrl", k: int = 3) -> list:
    """Search OKTIMAS memory for WebRL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webrl_get_info() -> dict:
    """Return WebRL integration info for discovery/registry."""
    return {
        "name": "WebRL",
        "repo": "https://github.com/THUDM/WebRL",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBRL_AVAILABLE,
        "load_error": _WEBRL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webrl_available",
            "webrl_memory_add",
            "webrl_memory_search",
        ],
    }


__all__ = [
    "is_webrl_available",
    "webrl_memory_add",
    "webrl_memory_search",
    "webrl_get_info",
]

if _WEBRL_AVAILABLE:
    _logger.info("WebRL adapter configured")
else:
    _logger.debug("WebRL adapter not configured")
