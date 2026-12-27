"""slack-bolt-js integration for OKTIMAS.

slack-bolt-js (unverified) [1514] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/slackapi/bolt-js

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BOLT_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOLT_JS_ENDPOINT = _val
        break
_BOLT_JS_AVAILABLE = bool(_BOLT_JS_ENDPOINT)
_BOLT_JS_IMPORT_ERROR = None if _BOLT_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the slack-bolt-js adapter"
)


_logger = logging.getLogger("oktimas.bolt_js")


def is_bolt_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOLT_JS_AVAILABLE


def bolt_js_memory_add(text: str, namespace: str = "bolt_js") -> str:
    """Store a note in the OKTIMAS memory layer under the slack-bolt-js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bolt_js_memory_search(query: str, namespace: str = "bolt_js", k: int = 3) -> list:
    """Search OKTIMAS memory for slack-bolt-js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bolt_js_get_info() -> dict:
    """Return slack-bolt-js integration info for discovery/registry."""
    return {
        "name": "slack-bolt-js",
        "repo": "https://github.com/slackapi/bolt-js",
        "license": "unverified",
        "kind": "adapter",
        "available": _BOLT_JS_AVAILABLE,
        "load_error": _BOLT_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bolt_js_available",
            "bolt_js_memory_add",
            "bolt_js_memory_search",
        ],
    }


__all__ = [
    "is_bolt_js_available",
    "bolt_js_memory_add",
    "bolt_js_memory_search",
    "bolt_js_get_info",
]

if _BOLT_JS_AVAILABLE:
    _logger.info("slack-bolt-js adapter configured")
else:
    _logger.debug("slack-bolt-js adapter not configured")
