"""reveal.js integration for OKTIMAS.

reveal.js (unverified) [1337] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hakimel/reveal.js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_REVEAL_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REVEAL_JS_ENDPOINT = _val
        break
_REVEAL_JS_AVAILABLE = bool(_REVEAL_JS_ENDPOINT)
_REVEAL_JS_IMPORT_ERROR = None if _REVEAL_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the reveal.js adapter"
)


_logger = logging.getLogger("oktimas.reveal_js")


def is_reveal_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REVEAL_JS_AVAILABLE


def reveal_js_memory_add(text: str, namespace: str = "reveal_js") -> str:
    """Store a note in the OKTIMAS memory layer under the reveal.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def reveal_js_memory_search(query: str, namespace: str = "reveal_js", k: int = 3) -> list:
    """Search OKTIMAS memory for reveal.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def reveal_js_get_info() -> dict:
    """Return reveal.js integration info for discovery/registry."""
    return {
        "name": "reveal.js",
        "repo": "https://github.com/hakimel/reveal.js",
        "license": "unverified",
        "kind": "adapter",
        "available": _REVEAL_JS_AVAILABLE,
        "load_error": _REVEAL_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_reveal_js_available",
            "reveal_js_memory_add",
            "reveal_js_memory_search",
        ],
    }


__all__ = [
    "is_reveal_js_available",
    "reveal_js_memory_add",
    "reveal_js_memory_search",
    "reveal_js_get_info",
]

if _REVEAL_JS_AVAILABLE:
    _logger.info("reveal.js adapter configured")
else:
    _logger.debug("reveal.js adapter not configured")
