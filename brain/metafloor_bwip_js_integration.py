"""metafloor/bwip-js integration for OKTIMAS.

metafloor/bwip-js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metafloor/bwip-js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METAFLOOR_BWIP_JS_URL',)
_METAFLOOR_BWIP_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METAFLOOR_BWIP_JS_ENDPOINT = _val
        break
_METAFLOOR_BWIP_JS_AVAILABLE = bool(_METAFLOOR_BWIP_JS_ENDPOINT)
_METAFLOOR_BWIP_JS_IMPORT_ERROR = None if _METAFLOOR_BWIP_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the metafloor/bwip-js adapter"
)


_logger = logging.getLogger("oktimas.metafloor_bwip_js")


def is_metafloor_bwip_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METAFLOOR_BWIP_JS_AVAILABLE


def metafloor_bwip_js_memory_add(text: str, namespace: str = "metafloor_bwip_js") -> str:
    """Store a note in the OKTIMAS memory layer under the metafloor/bwip-js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metafloor_bwip_js_memory_search(query: str, namespace: str = "metafloor_bwip_js", k: int = 3) -> list:
    """Search OKTIMAS memory for metafloor/bwip-js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metafloor_bwip_js_get_info() -> dict:
    """Return metafloor/bwip-js integration info for discovery/registry."""
    return {
        "name": "metafloor/bwip-js",
        "repo": "https://github.com/metafloor/bwip-js",
        "license": "unverified",
        "kind": "adapter",
        "available": _METAFLOOR_BWIP_JS_AVAILABLE,
        "load_error": _METAFLOOR_BWIP_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metafloor_bwip_js_available",
            "metafloor_bwip_js_memory_add",
            "metafloor_bwip_js_memory_search",
        ],
    }


__all__ = [
    "is_metafloor_bwip_js_available",
    "metafloor_bwip_js_memory_add",
    "metafloor_bwip_js_memory_search",
    "metafloor_bwip_js_get_info",
]

if _METAFLOOR_BWIP_JS_AVAILABLE:
    _logger.info("metafloor/bwip-js adapter configured")
else:
    _logger.debug("metafloor/bwip-js adapter not configured")
