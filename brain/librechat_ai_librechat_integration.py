"""LibreChat integration for OKTIMAS.

LibreChat (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/librechat-ai/librechat

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRECHAT_AI_LIBRECHAT_URL',)
_LIBRECHAT_AI_LIBRECHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRECHAT_AI_LIBRECHAT_ENDPOINT = _val
        break
_LIBRECHAT_AI_LIBRECHAT_AVAILABLE = bool(_LIBRECHAT_AI_LIBRECHAT_ENDPOINT)
_LIBRECHAT_AI_LIBRECHAT_IMPORT_ERROR = None if _LIBRECHAT_AI_LIBRECHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreChat adapter"
)


_logger = logging.getLogger("oktimas.librechat_ai_librechat")


def is_librechat_ai_librechat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRECHAT_AI_LIBRECHAT_AVAILABLE


def librechat_ai_librechat_memory_add(text: str, namespace: str = "librechat_ai_librechat") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librechat_ai_librechat_memory_search(query: str, namespace: str = "librechat_ai_librechat", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librechat_ai_librechat_get_info() -> dict:
    """Return LibreChat integration info for discovery/registry."""
    return {
        "name": "LibreChat",
        "repo": "https://github.com/librechat-ai/librechat",
        "license": "MIT",
        "kind": "adapter",
        "available": _LIBRECHAT_AI_LIBRECHAT_AVAILABLE,
        "load_error": _LIBRECHAT_AI_LIBRECHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librechat_ai_librechat_available",
            "librechat_ai_librechat_memory_add",
            "librechat_ai_librechat_memory_search",
        ],
    }


__all__ = [
    "is_librechat_ai_librechat_available",
    "librechat_ai_librechat_memory_add",
    "librechat_ai_librechat_memory_search",
    "librechat_ai_librechat_get_info",
]

if _LIBRECHAT_AI_LIBRECHAT_AVAILABLE:
    _logger.info("LibreChat adapter configured")
else:
    _logger.debug("LibreChat adapter not configured")
