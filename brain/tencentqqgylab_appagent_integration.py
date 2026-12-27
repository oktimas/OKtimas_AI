"""AppAgent integration for OKTIMAS.

AppAgent (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tencentqqgylab/appagent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENCENTQQGYLAB_APPAGENT_URL',)
_TENCENTQQGYLAB_APPAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENCENTQQGYLAB_APPAGENT_ENDPOINT = _val
        break
_TENCENTQQGYLAB_APPAGENT_AVAILABLE = bool(_TENCENTQQGYLAB_APPAGENT_ENDPOINT)
_TENCENTQQGYLAB_APPAGENT_IMPORT_ERROR = None if _TENCENTQQGYLAB_APPAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AppAgent adapter"
)


_logger = logging.getLogger("oktimas.tencentqqgylab_appagent")


def is_tencentqqgylab_appagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENCENTQQGYLAB_APPAGENT_AVAILABLE


def tencentqqgylab_appagent_memory_add(text: str, namespace: str = "tencentqqgylab_appagent") -> str:
    """Store a note in the OKTIMAS memory layer under the AppAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tencentqqgylab_appagent_memory_search(query: str, namespace: str = "tencentqqgylab_appagent", k: int = 3) -> list:
    """Search OKTIMAS memory for AppAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tencentqqgylab_appagent_get_info() -> dict:
    """Return AppAgent integration info for discovery/registry."""
    return {
        "name": "AppAgent",
        "repo": "https://github.com/tencentqqgylab/appagent",
        "license": "MIT",
        "kind": "adapter",
        "available": _TENCENTQQGYLAB_APPAGENT_AVAILABLE,
        "load_error": _TENCENTQQGYLAB_APPAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tencentqqgylab_appagent_available",
            "tencentqqgylab_appagent_memory_add",
            "tencentqqgylab_appagent_memory_search",
        ],
    }


__all__ = [
    "is_tencentqqgylab_appagent_available",
    "tencentqqgylab_appagent_memory_add",
    "tencentqqgylab_appagent_memory_search",
    "tencentqqgylab_appagent_get_info",
]

if _TENCENTQQGYLAB_APPAGENT_AVAILABLE:
    _logger.info("AppAgent adapter configured")
else:
    _logger.debug("AppAgent adapter not configured")
