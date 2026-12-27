"""tesseract.js integration for OKTIMAS.

tesseract.js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/naptha/tesseract.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TESSERACT_JS_URL',)
_TESSERACT_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TESSERACT_JS_ENDPOINT = _val
        break
_TESSERACT_JS_AVAILABLE = bool(_TESSERACT_JS_ENDPOINT)
_TESSERACT_JS_IMPORT_ERROR = None if _TESSERACT_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tesseract.js adapter"
)


_logger = logging.getLogger("oktimas.tesseract_js")


def is_tesseract_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TESSERACT_JS_AVAILABLE


def tesseract_js_memory_add(text: str, namespace: str = "tesseract_js") -> str:
    """Store a note in the OKTIMAS memory layer under the tesseract.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tesseract_js_memory_search(query: str, namespace: str = "tesseract_js", k: int = 3) -> list:
    """Search OKTIMAS memory for tesseract.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tesseract_js_get_info() -> dict:
    """Return tesseract.js integration info for discovery/registry."""
    return {
        "name": "tesseract.js",
        "repo": "https://github.com/naptha/tesseract.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _TESSERACT_JS_AVAILABLE,
        "load_error": _TESSERACT_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tesseract_js_available",
            "tesseract_js_memory_add",
            "tesseract_js_memory_search",
        ],
    }


__all__ = [
    "is_tesseract_js_available",
    "tesseract_js_memory_add",
    "tesseract_js_memory_search",
    "tesseract_js_get_info",
]

if _TESSERACT_JS_AVAILABLE:
    _logger.info("tesseract.js adapter configured")
else:
    _logger.debug("tesseract.js adapter not configured")
