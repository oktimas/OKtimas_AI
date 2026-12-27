"""openimis/openimis-fe_js integration for OKTIMAS.

openimis/openimis-fe_js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openimis/openimis-fe_js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENIMIS_OPENIMIS_FE_JS_URL',)
_OPENIMIS_OPENIMIS_FE_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENIMIS_OPENIMIS_FE_JS_ENDPOINT = _val
        break
_OPENIMIS_OPENIMIS_FE_JS_AVAILABLE = bool(_OPENIMIS_OPENIMIS_FE_JS_ENDPOINT)
_OPENIMIS_OPENIMIS_FE_JS_IMPORT_ERROR = None if _OPENIMIS_OPENIMIS_FE_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openimis/openimis-fe_js adapter"
)


_logger = logging.getLogger("oktimas.openimis_openimis_fe_js")


def is_openimis_openimis_fe_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENIMIS_OPENIMIS_FE_JS_AVAILABLE


def openimis_openimis_fe_js_memory_add(text: str, namespace: str = "openimis_openimis_fe_js") -> str:
    """Store a note in the OKTIMAS memory layer under the openimis/openimis-fe_js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openimis_openimis_fe_js_memory_search(query: str, namespace: str = "openimis_openimis_fe_js", k: int = 3) -> list:
    """Search OKTIMAS memory for openimis/openimis-fe_js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openimis_openimis_fe_js_get_info() -> dict:
    """Return openimis/openimis-fe_js integration info for discovery/registry."""
    return {
        "name": "openimis/openimis-fe_js",
        "repo": "https://github.com/openimis/openimis-fe_js",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENIMIS_OPENIMIS_FE_JS_AVAILABLE,
        "load_error": _OPENIMIS_OPENIMIS_FE_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openimis_openimis_fe_js_available",
            "openimis_openimis_fe_js_memory_add",
            "openimis_openimis_fe_js_memory_search",
        ],
    }


__all__ = [
    "is_openimis_openimis_fe_js_available",
    "openimis_openimis_fe_js_memory_add",
    "openimis_openimis_fe_js_memory_search",
    "openimis_openimis_fe_js_get_info",
]

if _OPENIMIS_OPENIMIS_FE_JS_AVAILABLE:
    _logger.info("openimis/openimis-fe_js adapter configured")
else:
    _logger.debug("openimis/openimis-fe_js adapter not configured")
