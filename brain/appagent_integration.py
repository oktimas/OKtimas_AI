"""AppAgent integration for OKTIMAS.

AppAgent (MIT) [B69] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TencentQQGYLab/AppAgent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APPAGENT_DIR',)
_APPAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APPAGENT_ENDPOINT = _val
        break
_APPAGENT_AVAILABLE = bool(_APPAGENT_ENDPOINT)
_APPAGENT_IMPORT_ERROR = None if _APPAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AppAgent adapter"
)


_logger = logging.getLogger("oktimas.appagent")


def is_appagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APPAGENT_AVAILABLE


def appagent_memory_add(text: str, namespace: str = "appagent") -> str:
    """Store a note in the OKTIMAS memory layer under the AppAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def appagent_memory_search(query: str, namespace: str = "appagent", k: int = 3) -> list:
    """Search OKTIMAS memory for AppAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def appagent_get_info() -> dict:
    """Return AppAgent integration info for discovery/registry."""
    return {
        "name": "AppAgent",
        "repo": "https://github.com/TencentQQGYLab/AppAgent",
        "license": "MIT",
        "kind": "adapter",
        "available": _APPAGENT_AVAILABLE,
        "load_error": _APPAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_appagent_available",
            "appagent_memory_add",
            "appagent_memory_search",
        ],
    }


__all__ = [
    "is_appagent_available",
    "appagent_memory_add",
    "appagent_memory_search",
    "appagent_get_info",
]

if _APPAGENT_AVAILABLE:
    _logger.info("AppAgent adapter configured")
else:
    _logger.debug("AppAgent adapter not configured")
