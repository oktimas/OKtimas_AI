"""futurepress/epub.js integration for OKTIMAS.

futurepress/epub.js (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/futurepress/epub.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FUTUREPRESS_EPUB_JS_URL',)
_FUTUREPRESS_EPUB_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FUTUREPRESS_EPUB_JS_ENDPOINT = _val
        break
_FUTUREPRESS_EPUB_JS_AVAILABLE = bool(_FUTUREPRESS_EPUB_JS_ENDPOINT)
_FUTUREPRESS_EPUB_JS_IMPORT_ERROR = None if _FUTUREPRESS_EPUB_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the futurepress/epub.js adapter"
)


_logger = logging.getLogger("oktimas.futurepress_epub_js")


def is_futurepress_epub_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FUTUREPRESS_EPUB_JS_AVAILABLE


def futurepress_epub_js_memory_add(text: str, namespace: str = "futurepress_epub_js") -> str:
    """Store a note in the OKTIMAS memory layer under the futurepress/epub.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def futurepress_epub_js_memory_search(query: str, namespace: str = "futurepress_epub_js", k: int = 3) -> list:
    """Search OKTIMAS memory for futurepress/epub.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def futurepress_epub_js_get_info() -> dict:
    """Return futurepress/epub.js integration info for discovery/registry."""
    return {
        "name": "futurepress/epub.js",
        "repo": "https://github.com/futurepress/epub.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _FUTUREPRESS_EPUB_JS_AVAILABLE,
        "load_error": _FUTUREPRESS_EPUB_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_futurepress_epub_js_available",
            "futurepress_epub_js_memory_add",
            "futurepress_epub_js_memory_search",
        ],
    }


__all__ = [
    "is_futurepress_epub_js_available",
    "futurepress_epub_js_memory_add",
    "futurepress_epub_js_memory_search",
    "futurepress_epub_js_get_info",
]

if _FUTUREPRESS_EPUB_JS_AVAILABLE:
    _logger.info("futurepress/epub.js adapter configured")
else:
    _logger.debug("futurepress/epub.js adapter not configured")
