"""AIlice integration for OKTIMAS.

AIlice (MIT) [57] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myshell-ai/AIlice

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AILICE_URL',)
_AILICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AILICE_ENDPOINT = _val
        break
_AILICE_AVAILABLE = bool(_AILICE_ENDPOINT)
_AILICE_IMPORT_ERROR = None if _AILICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AIlice adapter"
)


_logger = logging.getLogger("oktimas.ailice")


def is_ailice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AILICE_AVAILABLE


def ailice_memory_add(text: str, namespace: str = "ailice") -> str:
    """Store a note in the OKTIMAS memory layer under the AIlice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ailice_memory_search(query: str, namespace: str = "ailice", k: int = 3) -> list:
    """Search OKTIMAS memory for AIlice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ailice_get_info() -> dict:
    """Return AIlice integration info for discovery/registry."""
    return {
        "name": "AIlice",
        "repo": "https://github.com/myshell-ai/AIlice",
        "license": "MIT",
        "kind": "adapter",
        "available": _AILICE_AVAILABLE,
        "load_error": _AILICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ailice_available",
            "ailice_memory_add",
            "ailice_memory_search",
        ],
    }


__all__ = [
    "is_ailice_available",
    "ailice_memory_add",
    "ailice_memory_search",
    "ailice_get_info",
]

if _AILICE_AVAILABLE:
    _logger.info("AIlice adapter configured")
else:
    _logger.debug("AIlice adapter not configured")
