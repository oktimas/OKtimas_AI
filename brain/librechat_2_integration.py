"""LibreChat integration for OKTIMAS.

LibreChat (unverified) [312] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LibreChat-AI/LibreChat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBRECHAT_2_URL',)
_LIBRECHAT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBRECHAT_2_ENDPOINT = _val
        break
_LIBRECHAT_2_AVAILABLE = bool(_LIBRECHAT_2_ENDPOINT)
_LIBRECHAT_2_IMPORT_ERROR = None if _LIBRECHAT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LibreChat adapter"
)


_logger = logging.getLogger("oktimas.librechat_2")


def is_librechat_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBRECHAT_2_AVAILABLE


def librechat_2_memory_add(text: str, namespace: str = "librechat_2") -> str:
    """Store a note in the OKTIMAS memory layer under the LibreChat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def librechat_2_memory_search(query: str, namespace: str = "librechat_2", k: int = 3) -> list:
    """Search OKTIMAS memory for LibreChat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def librechat_2_get_info() -> dict:
    """Return LibreChat integration info for discovery/registry."""
    return {
        "name": "LibreChat",
        "repo": "https://github.com/LibreChat-AI/LibreChat",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBRECHAT_2_AVAILABLE,
        "load_error": _LIBRECHAT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_librechat_2_available",
            "librechat_2_memory_add",
            "librechat_2_memory_search",
        ],
    }


__all__ = [
    "is_librechat_2_available",
    "librechat_2_memory_add",
    "librechat_2_memory_search",
    "librechat_2_get_info",
]

if _LIBRECHAT_2_AVAILABLE:
    _logger.info("LibreChat adapter configured")
else:
    _logger.debug("LibreChat adapter not configured")
