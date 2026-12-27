"""Next.js integration for OKTIMAS.

Next.js (unverified) [1198] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vercel/next.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NEXT_JS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXT_JS_2_ENDPOINT = _val
        break
_NEXT_JS_2_AVAILABLE = bool(_NEXT_JS_2_ENDPOINT)
_NEXT_JS_2_IMPORT_ERROR = None if _NEXT_JS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Next.js adapter"
)


_logger = logging.getLogger("oktimas.next_js_2")


def is_next_js_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXT_JS_2_AVAILABLE


def next_js_2_memory_add(text: str, namespace: str = "next_js_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Next.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def next_js_2_memory_search(query: str, namespace: str = "next_js_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Next.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def next_js_2_get_info() -> dict:
    """Return Next.js integration info for discovery/registry."""
    return {
        "name": "Next.js",
        "repo": "https://github.com/vercel/next.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXT_JS_2_AVAILABLE,
        "load_error": _NEXT_JS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_next_js_2_available",
            "next_js_2_memory_add",
            "next_js_2_memory_search",
        ],
    }


__all__ = [
    "is_next_js_2_available",
    "next_js_2_memory_add",
    "next_js_2_memory_search",
    "next_js_2_get_info",
]

if _NEXT_JS_2_AVAILABLE:
    _logger.info("Next.js adapter configured")
else:
    _logger.debug("Next.js adapter not configured")
