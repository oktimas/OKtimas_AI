"""js integration for OKTIMAS.

js (AGPL-3.0) [64] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/proficientai/js

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JS_URL',)
_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JS_ENDPOINT = _val
        break
_JS_AVAILABLE = bool(_JS_ENDPOINT)
_JS_IMPORT_ERROR = None if _JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the js adapter"
)


_logger = logging.getLogger("oktimas.js")


def is_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JS_AVAILABLE


def js_memory_add(text: str, namespace: str = "js") -> str:
    """Store a note in the OKTIMAS memory layer under the js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def js_memory_search(query: str, namespace: str = "js", k: int = 3) -> list:
    """Search OKTIMAS memory for js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def js_get_info() -> dict:
    """Return js integration info for discovery/registry."""
    return {
        "name": "js",
        "repo": "https://github.com/proficientai/js",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _JS_AVAILABLE,
        "load_error": _JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_js_available",
            "js_memory_add",
            "js_memory_search",
        ],
    }


__all__ = [
    "is_js_available",
    "js_memory_add",
    "js_memory_search",
    "js_get_info",
]

if _JS_AVAILABLE:
    _logger.info("js adapter configured")
else:
    _logger.debug("js adapter not configured")
