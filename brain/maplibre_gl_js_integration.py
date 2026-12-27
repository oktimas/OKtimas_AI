"""MapLibre GL JS integration for OKTIMAS.

MapLibre GL JS (unverified) [786] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/maplibre/maplibre-gl-js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MAPLIBRE_GL_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAPLIBRE_GL_JS_ENDPOINT = _val
        break
_MAPLIBRE_GL_JS_AVAILABLE = bool(_MAPLIBRE_GL_JS_ENDPOINT)
_MAPLIBRE_GL_JS_IMPORT_ERROR = None if _MAPLIBRE_GL_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MapLibre GL JS adapter"
)


_logger = logging.getLogger("oktimas.maplibre_gl_js")


def is_maplibre_gl_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAPLIBRE_GL_JS_AVAILABLE


def maplibre_gl_js_memory_add(text: str, namespace: str = "maplibre_gl_js") -> str:
    """Store a note in the OKTIMAS memory layer under the MapLibre GL JS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maplibre_gl_js_memory_search(query: str, namespace: str = "maplibre_gl_js", k: int = 3) -> list:
    """Search OKTIMAS memory for MapLibre GL JS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maplibre_gl_js_get_info() -> dict:
    """Return MapLibre GL JS integration info for discovery/registry."""
    return {
        "name": "MapLibre GL JS",
        "repo": "https://github.com/maplibre/maplibre-gl-js",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAPLIBRE_GL_JS_AVAILABLE,
        "load_error": _MAPLIBRE_GL_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maplibre_gl_js_available",
            "maplibre_gl_js_memory_add",
            "maplibre_gl_js_memory_search",
        ],
    }


__all__ = [
    "is_maplibre_gl_js_available",
    "maplibre_gl_js_memory_add",
    "maplibre_gl_js_memory_search",
    "maplibre_gl_js_get_info",
]

if _MAPLIBRE_GL_JS_AVAILABLE:
    _logger.info("MapLibre GL JS adapter configured")
else:
    _logger.debug("MapLibre GL JS adapter not configured")
