"""nut.js integration for OKTIMAS.

nut.js (unverified) [46] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nut-tree/nut.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NUT_JS_URL',)
_NUT_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NUT_JS_ENDPOINT = _val
        break
_NUT_JS_AVAILABLE = bool(_NUT_JS_ENDPOINT)
_NUT_JS_IMPORT_ERROR = None if _NUT_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nut.js adapter"
)


_logger = logging.getLogger("oktimas.nut_js")


def is_nut_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NUT_JS_AVAILABLE


def nut_js_memory_add(text: str, namespace: str = "nut_js") -> str:
    """Store a note in the OKTIMAS memory layer under the nut.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nut_js_memory_search(query: str, namespace: str = "nut_js", k: int = 3) -> list:
    """Search OKTIMAS memory for nut.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nut_js_get_info() -> dict:
    """Return nut.js integration info for discovery/registry."""
    return {
        "name": "nut.js",
        "repo": "https://github.com/nut-tree/nut.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _NUT_JS_AVAILABLE,
        "load_error": _NUT_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nut_js_available",
            "nut_js_memory_add",
            "nut_js_memory_search",
        ],
    }


__all__ = [
    "is_nut_js_available",
    "nut_js_memory_add",
    "nut_js_memory_search",
    "nut_js_get_info",
]

if _NUT_JS_AVAILABLE:
    _logger.info("nut.js adapter configured")
else:
    _logger.debug("nut.js adapter not configured")
