"""serve integration for OKTIMAS.

serve (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jina-ai/serve

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JINA_AI_SERVE_URL',)
_JINA_AI_SERVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JINA_AI_SERVE_ENDPOINT = _val
        break
_JINA_AI_SERVE_AVAILABLE = bool(_JINA_AI_SERVE_ENDPOINT)
_JINA_AI_SERVE_IMPORT_ERROR = None if _JINA_AI_SERVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the serve adapter"
)


_logger = logging.getLogger("oktimas.jina_ai_serve")


def is_jina_ai_serve_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JINA_AI_SERVE_AVAILABLE


def jina_ai_serve_memory_add(text: str, namespace: str = "jina_ai_serve") -> str:
    """Store a note in the OKTIMAS memory layer under the serve namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jina_ai_serve_memory_search(query: str, namespace: str = "jina_ai_serve", k: int = 3) -> list:
    """Search OKTIMAS memory for serve notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jina_ai_serve_get_info() -> dict:
    """Return serve integration info for discovery/registry."""
    return {
        "name": "serve",
        "repo": "https://github.com/jina-ai/serve",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _JINA_AI_SERVE_AVAILABLE,
        "load_error": _JINA_AI_SERVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jina_ai_serve_available",
            "jina_ai_serve_memory_add",
            "jina_ai_serve_memory_search",
        ],
    }


__all__ = [
    "is_jina_ai_serve_available",
    "jina_ai_serve_memory_add",
    "jina_ai_serve_memory_search",
    "jina_ai_serve_get_info",
]

if _JINA_AI_SERVE_AVAILABLE:
    _logger.info("serve adapter configured")
else:
    _logger.debug("serve adapter not configured")
