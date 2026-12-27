"""Browser Use Web UI integration for OKTIMAS.

Browser Use Web UI (MIT) [B76] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/browser-use/web-ui

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BROWSER_USE_WEBUI_URL',)
_BROWSER_USE_WEBUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BROWSER_USE_WEBUI_ENDPOINT = _val
        break
_BROWSER_USE_WEBUI_AVAILABLE = bool(_BROWSER_USE_WEBUI_ENDPOINT)
_BROWSER_USE_WEBUI_IMPORT_ERROR = None if _BROWSER_USE_WEBUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Browser Use Web UI adapter"
)


_logger = logging.getLogger("oktimas.browser_use_webui")


def is_browser_use_webui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BROWSER_USE_WEBUI_AVAILABLE


def browser_use_webui_memory_add(text: str, namespace: str = "browser_use_webui") -> str:
    """Store a note in the OKTIMAS memory layer under the Browser Use Web UI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def browser_use_webui_memory_search(query: str, namespace: str = "browser_use_webui", k: int = 3) -> list:
    """Search OKTIMAS memory for Browser Use Web UI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def browser_use_webui_get_info() -> dict:
    """Return Browser Use Web UI integration info for discovery/registry."""
    return {
        "name": "Browser Use Web UI",
        "repo": "https://github.com/browser-use/web-ui",
        "license": "MIT",
        "kind": "adapter",
        "available": _BROWSER_USE_WEBUI_AVAILABLE,
        "load_error": _BROWSER_USE_WEBUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_browser_use_webui_available",
            "browser_use_webui_memory_add",
            "browser_use_webui_memory_search",
        ],
    }


__all__ = [
    "is_browser_use_webui_available",
    "browser_use_webui_memory_add",
    "browser_use_webui_memory_search",
    "browser_use_webui_get_info",
]

if _BROWSER_USE_WEBUI_AVAILABLE:
    _logger.info("Browser Use Web UI adapter configured")
else:
    _logger.debug("Browser Use Web UI adapter not configured")
