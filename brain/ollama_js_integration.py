"""Ollama JS integration for OKTIMAS.

Ollama JS (MIT) [B107] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ollama/ollama-js

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OLLAMA_JS_DIR',)
_OLLAMA_JS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OLLAMA_JS_ENDPOINT = _val
        break
_OLLAMA_JS_AVAILABLE = bool(_OLLAMA_JS_ENDPOINT)
_OLLAMA_JS_IMPORT_ERROR = None if _OLLAMA_JS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ollama JS adapter"
)


_logger = logging.getLogger("oktimas.ollama_js")


def is_ollama_js_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OLLAMA_JS_AVAILABLE


def ollama_js_memory_add(text: str, namespace: str = "ollama_js") -> str:
    """Store a note in the OKTIMAS memory layer under the Ollama JS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ollama_js_memory_search(query: str, namespace: str = "ollama_js", k: int = 3) -> list:
    """Search OKTIMAS memory for Ollama JS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ollama_js_get_info() -> dict:
    """Return Ollama JS integration info for discovery/registry."""
    return {
        "name": "Ollama JS",
        "repo": "https://github.com/ollama/ollama-js",
        "license": "MIT",
        "kind": "adapter",
        "available": _OLLAMA_JS_AVAILABLE,
        "load_error": _OLLAMA_JS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ollama_js_available",
            "ollama_js_memory_add",
            "ollama_js_memory_search",
        ],
    }


__all__ = [
    "is_ollama_js_available",
    "ollama_js_memory_add",
    "ollama_js_memory_search",
    "ollama_js_get_info",
]

if _OLLAMA_JS_AVAILABLE:
    _logger.info("Ollama JS adapter configured")
else:
    _logger.debug("Ollama JS adapter not configured")
