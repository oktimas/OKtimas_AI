"""whatsapp-web.js integration for OKTIMAS.

WhatsApp Web JS client; local gateway bridge.
https://github.com/pedroslopez/whatsapp-web.js

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHATSAPP_WEB_GATEWAY_URL',)
_WHATSAPP_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHATSAPP_WEB_ENDPOINT = _val
        break
_WHATSAPP_WEB_AVAILABLE = bool(_WHATSAPP_WEB_ENDPOINT)
_WHATSAPP_WEB_IMPORT_ERROR = None if _WHATSAPP_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the whatsapp-web.js adapter"
)


_logger = logging.getLogger("oktimas.whatsapp_web")


def is_whatsapp_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHATSAPP_WEB_AVAILABLE


def whatsapp_web_memory_add(text: str, namespace: str = "whatsapp_web") -> str:
    """Store a note in the OKTIMAS memory layer under the whatsapp-web.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whatsapp_web_memory_search(query: str, namespace: str = "whatsapp_web", k: int = 3) -> list:
    """Search OKTIMAS memory for whatsapp-web.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whatsapp_web_get_info() -> dict:
    """Return whatsapp-web.js integration info for discovery/registry."""
    return {
        "name": "whatsapp-web.js",
        "repo": "https://github.com/pedroslopez/whatsapp-web.js",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _WHATSAPP_WEB_AVAILABLE,
        "load_error": _WHATSAPP_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whatsapp_web_available",
            "whatsapp_web_memory_add",
            "whatsapp_web_memory_search",
        ],
    }


__all__ = [
    "is_whatsapp_web_available",
    "whatsapp_web_memory_add",
    "whatsapp_web_memory_search",
    "whatsapp_web_get_info",
]

if _WHATSAPP_WEB_AVAILABLE:
    _logger.info("whatsapp-web.js adapter configured")
else:
    _logger.debug("whatsapp-web.js adapter not configured")
