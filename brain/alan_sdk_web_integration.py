"""alan-sdk-web integration for OKTIMAS.

alan-sdk-web (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alan-ai/alan-sdk-web

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALAN_SDK_WEB_URL',)
_ALAN_SDK_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALAN_SDK_WEB_ENDPOINT = _val
        break
_ALAN_SDK_WEB_AVAILABLE = bool(_ALAN_SDK_WEB_ENDPOINT)
_ALAN_SDK_WEB_IMPORT_ERROR = None if _ALAN_SDK_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the alan-sdk-web adapter"
)


_logger = logging.getLogger("oktimas.alan_sdk_web")


def is_alan_sdk_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALAN_SDK_WEB_AVAILABLE


def alan_sdk_web_memory_add(text: str, namespace: str = "alan_sdk_web") -> str:
    """Store a note in the OKTIMAS memory layer under the alan-sdk-web namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alan_sdk_web_memory_search(query: str, namespace: str = "alan_sdk_web", k: int = 3) -> list:
    """Search OKTIMAS memory for alan-sdk-web notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alan_sdk_web_get_info() -> dict:
    """Return alan-sdk-web integration info for discovery/registry."""
    return {
        "name": "alan-sdk-web",
        "repo": "https://github.com/alan-ai/alan-sdk-web",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALAN_SDK_WEB_AVAILABLE,
        "load_error": _ALAN_SDK_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alan_sdk_web_available",
            "alan_sdk_web_memory_add",
            "alan_sdk_web_memory_search",
        ],
    }


__all__ = [
    "is_alan_sdk_web_available",
    "alan_sdk_web_memory_add",
    "alan_sdk_web_memory_search",
    "alan_sdk_web_get_info",
]

if _ALAN_SDK_WEB_AVAILABLE:
    _logger.info("alan-sdk-web adapter configured")
else:
    _logger.debug("alan-sdk-web adapter not configured")
