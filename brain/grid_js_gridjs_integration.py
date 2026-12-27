"""grid-js/gridjs integration for OKTIMAS.

grid-js/gridjs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grid-js/gridjs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRID_JS_GRIDJS_URL',)
_GRID_JS_GRIDJS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRID_JS_GRIDJS_ENDPOINT = _val
        break
_GRID_JS_GRIDJS_AVAILABLE = bool(_GRID_JS_GRIDJS_ENDPOINT)
_GRID_JS_GRIDJS_IMPORT_ERROR = None if _GRID_JS_GRIDJS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the grid-js/gridjs adapter"
)


_logger = logging.getLogger("oktimas.grid_js_gridjs")


def is_grid_js_gridjs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRID_JS_GRIDJS_AVAILABLE


def grid_js_gridjs_memory_add(text: str, namespace: str = "grid_js_gridjs") -> str:
    """Store a note in the OKTIMAS memory layer under the grid-js/gridjs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grid_js_gridjs_memory_search(query: str, namespace: str = "grid_js_gridjs", k: int = 3) -> list:
    """Search OKTIMAS memory for grid-js/gridjs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grid_js_gridjs_get_info() -> dict:
    """Return grid-js/gridjs integration info for discovery/registry."""
    return {
        "name": "grid-js/gridjs",
        "repo": "https://github.com/grid-js/gridjs",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRID_JS_GRIDJS_AVAILABLE,
        "load_error": _GRID_JS_GRIDJS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grid_js_gridjs_available",
            "grid_js_gridjs_memory_add",
            "grid_js_gridjs_memory_search",
        ],
    }


__all__ = [
    "is_grid_js_gridjs_available",
    "grid_js_gridjs_memory_add",
    "grid_js_gridjs_memory_search",
    "grid_js_gridjs_get_info",
]

if _GRID_JS_GRIDJS_AVAILABLE:
    _logger.info("grid-js/gridjs adapter configured")
else:
    _logger.debug("grid-js/gridjs adapter not configured")
