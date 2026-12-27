"""ChildMindInstitute/mindlogger-app integration for OKTIMAS.

ChildMindInstitute/mindlogger-app (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ChildMindInstitute/mindlogger-app

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHILDMINDINSTITUTE_MINDLOGGER_APP_URL',)
_CHILDMINDINSTITUTE_MINDLOGGER_APP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHILDMINDINSTITUTE_MINDLOGGER_APP_ENDPOINT = _val
        break
_CHILDMINDINSTITUTE_MINDLOGGER_APP_AVAILABLE = bool(_CHILDMINDINSTITUTE_MINDLOGGER_APP_ENDPOINT)
_CHILDMINDINSTITUTE_MINDLOGGER_APP_IMPORT_ERROR = None if _CHILDMINDINSTITUTE_MINDLOGGER_APP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChildMindInstitute/mindlogger-app adapter"
)


_logger = logging.getLogger("oktimas.childmindinstitute_mindlogger_app")


def is_childmindinstitute_mindlogger_app_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHILDMINDINSTITUTE_MINDLOGGER_APP_AVAILABLE


def childmindinstitute_mindlogger_app_memory_add(text: str, namespace: str = "childmindinstitute_mindlogger_app") -> str:
    """Store a note in the OKTIMAS memory layer under the ChildMindInstitute/mindlogger-app namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def childmindinstitute_mindlogger_app_memory_search(query: str, namespace: str = "childmindinstitute_mindlogger_app", k: int = 3) -> list:
    """Search OKTIMAS memory for ChildMindInstitute/mindlogger-app notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def childmindinstitute_mindlogger_app_get_info() -> dict:
    """Return ChildMindInstitute/mindlogger-app integration info for discovery/registry."""
    return {
        "name": "ChildMindInstitute/mindlogger-app",
        "repo": "https://github.com/ChildMindInstitute/mindlogger-app",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHILDMINDINSTITUTE_MINDLOGGER_APP_AVAILABLE,
        "load_error": _CHILDMINDINSTITUTE_MINDLOGGER_APP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_childmindinstitute_mindlogger_app_available",
            "childmindinstitute_mindlogger_app_memory_add",
            "childmindinstitute_mindlogger_app_memory_search",
        ],
    }


__all__ = [
    "is_childmindinstitute_mindlogger_app_available",
    "childmindinstitute_mindlogger_app_memory_add",
    "childmindinstitute_mindlogger_app_memory_search",
    "childmindinstitute_mindlogger_app_get_info",
]

if _CHILDMINDINSTITUTE_MINDLOGGER_APP_AVAILABLE:
    _logger.info("ChildMindInstitute/mindlogger-app adapter configured")
else:
    _logger.debug("ChildMindInstitute/mindlogger-app adapter not configured")
