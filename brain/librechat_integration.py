"""LibreChat-AI/LibreChat integration for OKTIMAS.

LibreChat-AI/LibreChat (MIT) [1631] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreChat-AI/LibreChat

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRECHAT_URL',)
_LIBRECHAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRECHAT_ENDPOINT = _val
        break
_LIBRECHAT_AVAILABLE = bool(_LIBRECHAT_ENDPOINT)
_LIBRECHAT_IMPORT_ERROR = None if _LIBRECHAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreChat-AI/LibreChat adapter"
)


_logger = logging.getLogger("oktimas.librechat")


def is_librechat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRECHAT_AVAILABLE


def librechat_memory_add(text: str, namespace: str = "librechat") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreChat-AI/LibreChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librechat_memory_search(query: str, namespace: str = "librechat", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreChat-AI/LibreChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librechat_get_info() -> dict:
    """Return LibreChat-AI/LibreChat integration info for discovery/registry."""
    return {
        "name": "LibreChat-AI/LibreChat",
        "repo": "https://github.com/LibreChat-AI/LibreChat",
        "license": "MIT",
        "kind": "adapter",
        "available": _LIBRECHAT_AVAILABLE,
        "load_error": _LIBRECHAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librechat_available",
            "librechat_memory_add",
            "librechat_memory_search",
        ],
    }


__all__ = [
    "is_librechat_available",
    "librechat_memory_add",
    "librechat_memory_search",
    "librechat_get_info",
]

if _LIBRECHAT_AVAILABLE:
    _logger.info("LibreChat-AI/LibreChat adapter configured")
else:
    _logger.debug("LibreChat-AI/LibreChat adapter not configured")
