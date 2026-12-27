"""AutoGPT.js integration for OKTIMAS.

AutoGPT.js (MIT) [88] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zabirauf/AutoGPT.js

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOGPT_JS_URL',)
_AUTOGPT_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOGPT_JS_ENDPOINT = _val
        break
_AUTOGPT_JS_AVAILABLE = bool(_AUTOGPT_JS_ENDPOINT)
_AUTOGPT_JS_IMPORT_ERROR = None if _AUTOGPT_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoGPT.js adapter"
)


_logger = logging.getLogger("oktimas.autogpt_js")


def is_autogpt_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOGPT_JS_AVAILABLE


def autogpt_js_memory_add(text: str, namespace: str = "autogpt_js") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoGPT.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autogpt_js_memory_search(query: str, namespace: str = "autogpt_js", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoGPT.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autogpt_js_get_info() -> dict:
    """Return AutoGPT.js integration info for discovery/registry."""
    return {
        "name": "AutoGPT.js",
        "repo": "https://github.com/zabirauf/AutoGPT.js",
        "license": "MIT",
        "kind": "adapter",
        "available": _AUTOGPT_JS_AVAILABLE,
        "load_error": _AUTOGPT_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autogpt_js_available",
            "autogpt_js_memory_add",
            "autogpt_js_memory_search",
        ],
    }


__all__ = [
    "is_autogpt_js_available",
    "autogpt_js_memory_add",
    "autogpt_js_memory_search",
    "autogpt_js_get_info",
]

if _AUTOGPT_JS_AVAILABLE:
    _logger.info("AutoGPT.js adapter configured")
else:
    _logger.debug("AutoGPT.js adapter not configured")
