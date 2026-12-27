"""web-ui integration for OKTIMAS.

web-ui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browser-use/web-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEB_UI_URL',)
_WEB_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEB_UI_ENDPOINT = _val
        break
_WEB_UI_AVAILABLE = bool(_WEB_UI_ENDPOINT)
_WEB_UI_IMPORT_ERROR = None if _WEB_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the web-ui adapter"
)


_logger = logging.getLogger("oktimas.web_ui")


def is_web_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEB_UI_AVAILABLE


def web_ui_memory_add(text: str, namespace: str = "web_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the web-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def web_ui_memory_search(query: str, namespace: str = "web_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for web-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def web_ui_get_info() -> dict:
    """Return web-ui integration info for discovery/registry."""
    return {
        "name": "web-ui",
        "repo": "https://github.com/browser-use/web-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEB_UI_AVAILABLE,
        "load_error": _WEB_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_web_ui_available",
            "web_ui_memory_add",
            "web_ui_memory_search",
        ],
    }


__all__ = [
    "is_web_ui_available",
    "web_ui_memory_add",
    "web_ui_memory_search",
    "web_ui_get_info",
]

if _WEB_UI_AVAILABLE:
    _logger.info("web-ui adapter configured")
else:
    _logger.debug("web-ui adapter not configured")
