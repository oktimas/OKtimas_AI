"""openedx/frontend-app-learning integration for OKTIMAS.

openedx/frontend-app-learning (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openedx/frontend-app-learning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENEDX_FRONTEND_APP_LEARNING_URL',)
_OPENEDX_FRONTEND_APP_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENEDX_FRONTEND_APP_LEARNING_ENDPOINT = _val
        break
_OPENEDX_FRONTEND_APP_LEARNING_AVAILABLE = bool(_OPENEDX_FRONTEND_APP_LEARNING_ENDPOINT)
_OPENEDX_FRONTEND_APP_LEARNING_IMPORT_ERROR = None if _OPENEDX_FRONTEND_APP_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openedx/frontend-app-learning adapter"
)


_logger = logging.getLogger("oktimas.openedx_frontend_app_learning")


def is_openedx_frontend_app_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENEDX_FRONTEND_APP_LEARNING_AVAILABLE


def openedx_frontend_app_learning_memory_add(text: str, namespace: str = "openedx_frontend_app_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the openedx/frontend-app-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openedx_frontend_app_learning_memory_search(query: str, namespace: str = "openedx_frontend_app_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for openedx/frontend-app-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openedx_frontend_app_learning_get_info() -> dict:
    """Return openedx/frontend-app-learning integration info for discovery/registry."""
    return {
        "name": "openedx/frontend-app-learning",
        "repo": "https://github.com/openedx/frontend-app-learning",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENEDX_FRONTEND_APP_LEARNING_AVAILABLE,
        "load_error": _OPENEDX_FRONTEND_APP_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openedx_frontend_app_learning_available",
            "openedx_frontend_app_learning_memory_add",
            "openedx_frontend_app_learning_memory_search",
        ],
    }


__all__ = [
    "is_openedx_frontend_app_learning_available",
    "openedx_frontend_app_learning_memory_add",
    "openedx_frontend_app_learning_memory_search",
    "openedx_frontend_app_learning_get_info",
]

if _OPENEDX_FRONTEND_APP_LEARNING_AVAILABLE:
    _logger.info("openedx/frontend-app-learning adapter configured")
else:
    _logger.debug("openedx/frontend-app-learning adapter not configured")
