"""gs1/GS1DigitalLinkToolkit.js integration for OKTIMAS.

gs1/GS1DigitalLinkToolkit.js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gs1/GS1DigitalLinkToolkit.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GS1_GS1DIGITALLINKTOOLKIT_JS_URL',)
_GS1_GS1DIGITALLINKTOOLKIT_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GS1_GS1DIGITALLINKTOOLKIT_JS_ENDPOINT = _val
        break
_GS1_GS1DIGITALLINKTOOLKIT_JS_AVAILABLE = bool(_GS1_GS1DIGITALLINKTOOLKIT_JS_ENDPOINT)
_GS1_GS1DIGITALLINKTOOLKIT_JS_IMPORT_ERROR = None if _GS1_GS1DIGITALLINKTOOLKIT_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gs1/GS1DigitalLinkToolkit.js adapter"
)


_logger = logging.getLogger("oktimas.gs1_gs1digitallinktoolkit_js")


def is_gs1_gs1digitallinktoolkit_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GS1_GS1DIGITALLINKTOOLKIT_JS_AVAILABLE


def gs1_gs1digitallinktoolkit_js_memory_add(text: str, namespace: str = "gs1_gs1digitallinktoolkit_js") -> str:
    """Store a note in the OKTIMAS memory layer under the gs1/GS1DigitalLinkToolkit.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gs1_gs1digitallinktoolkit_js_memory_search(query: str, namespace: str = "gs1_gs1digitallinktoolkit_js", k: int = 3) -> list:
    """Search OKTIMAS memory for gs1/GS1DigitalLinkToolkit.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gs1_gs1digitallinktoolkit_js_get_info() -> dict:
    """Return gs1/GS1DigitalLinkToolkit.js integration info for discovery/registry."""
    return {
        "name": "gs1/GS1DigitalLinkToolkit.js",
        "repo": "https://github.com/gs1/GS1DigitalLinkToolkit.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _GS1_GS1DIGITALLINKTOOLKIT_JS_AVAILABLE,
        "load_error": _GS1_GS1DIGITALLINKTOOLKIT_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gs1_gs1digitallinktoolkit_js_available",
            "gs1_gs1digitallinktoolkit_js_memory_add",
            "gs1_gs1digitallinktoolkit_js_memory_search",
        ],
    }


__all__ = [
    "is_gs1_gs1digitallinktoolkit_js_available",
    "gs1_gs1digitallinktoolkit_js_memory_add",
    "gs1_gs1digitallinktoolkit_js_memory_search",
    "gs1_gs1digitallinktoolkit_js_get_info",
]

if _GS1_GS1DIGITALLINKTOOLKIT_JS_AVAILABLE:
    _logger.info("gs1/GS1DigitalLinkToolkit.js adapter configured")
else:
    _logger.debug("gs1/GS1DigitalLinkToolkit.js adapter not configured")
