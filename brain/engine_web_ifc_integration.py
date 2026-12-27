"""web-ifc integration for OKTIMAS.

web-ifc (unverified) [874] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ThatOpen/engine_web-ifc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ENGINE_WEB_IFC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENGINE_WEB_IFC_ENDPOINT = _val
        break
_ENGINE_WEB_IFC_AVAILABLE = bool(_ENGINE_WEB_IFC_ENDPOINT)
_ENGINE_WEB_IFC_IMPORT_ERROR = None if _ENGINE_WEB_IFC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the web-ifc adapter"
)


_logger = logging.getLogger("oktimas.engine_web_ifc")


def is_engine_web_ifc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENGINE_WEB_IFC_AVAILABLE


def engine_web_ifc_memory_add(text: str, namespace: str = "engine_web_ifc") -> str:
    """Store a note in the OKTIMAS memory layer under the web-ifc namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def engine_web_ifc_memory_search(query: str, namespace: str = "engine_web_ifc", k: int = 3) -> list:
    """Search OKTIMAS memory for web-ifc notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def engine_web_ifc_get_info() -> dict:
    """Return web-ifc integration info for discovery/registry."""
    return {
        "name": "web-ifc",
        "repo": "https://github.com/ThatOpen/engine_web-ifc",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENGINE_WEB_IFC_AVAILABLE,
        "load_error": _ENGINE_WEB_IFC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_engine_web_ifc_available",
            "engine_web_ifc_memory_add",
            "engine_web_ifc_memory_search",
        ],
    }


__all__ = [
    "is_engine_web_ifc_available",
    "engine_web_ifc_memory_add",
    "engine_web_ifc_memory_search",
    "engine_web_ifc_get_info",
]

if _ENGINE_WEB_IFC_AVAILABLE:
    _logger.info("web-ifc adapter configured")
else:
    _logger.debug("web-ifc adapter not configured")
