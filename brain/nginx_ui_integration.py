"""nginx-ui integration for OKTIMAS.

nginx-ui (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/0xjacky/nginx-ui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NGINX_UI_URL',)
_NGINX_UI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NGINX_UI_ENDPOINT = _val
        break
_NGINX_UI_AVAILABLE = bool(_NGINX_UI_ENDPOINT)
_NGINX_UI_IMPORT_ERROR = None if _NGINX_UI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nginx-ui adapter"
)


_logger = logging.getLogger("oktimas.nginx_ui")


def is_nginx_ui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NGINX_UI_AVAILABLE


def nginx_ui_memory_add(text: str, namespace: str = "nginx_ui") -> str:
    """Store a note in the OKTIMAS memory layer under the nginx-ui namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nginx_ui_memory_search(query: str, namespace: str = "nginx_ui", k: int = 3) -> list:
    """Search OKTIMAS memory for nginx-ui notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nginx_ui_get_info() -> dict:
    """Return nginx-ui integration info for discovery/registry."""
    return {
        "name": "nginx-ui",
        "repo": "https://github.com/0xjacky/nginx-ui",
        "license": "unverified",
        "kind": "adapter",
        "available": _NGINX_UI_AVAILABLE,
        "load_error": _NGINX_UI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nginx_ui_available",
            "nginx_ui_memory_add",
            "nginx_ui_memory_search",
        ],
    }


__all__ = [
    "is_nginx_ui_available",
    "nginx_ui_memory_add",
    "nginx_ui_memory_search",
    "nginx_ui_get_info",
]

if _NGINX_UI_AVAILABLE:
    _logger.info("nginx-ui adapter configured")
else:
    _logger.debug("nginx-ui adapter not configured")
