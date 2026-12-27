"""paperclip integration for OKTIMAS.

paperclip (MIT) [1] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paperclipai/paperclip

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAPERCLIP_URL',)
_PAPERCLIP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAPERCLIP_ENDPOINT = _val
        break
_PAPERCLIP_AVAILABLE = bool(_PAPERCLIP_ENDPOINT)
_PAPERCLIP_IMPORT_ERROR = None if _PAPERCLIP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the paperclip adapter"
)


_logger = logging.getLogger("oktimas.paperclip")


def is_paperclip_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAPERCLIP_AVAILABLE


def paperclip_memory_add(text: str, namespace: str = "paperclip") -> str:
    """Store a note in the OKTIMAS memory layer under the paperclip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paperclip_memory_search(query: str, namespace: str = "paperclip", k: int = 3) -> list:
    """Search OKTIMAS memory for paperclip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paperclip_get_info() -> dict:
    """Return paperclip integration info for discovery/registry."""
    return {
        "name": "paperclip",
        "repo": "https://github.com/paperclipai/paperclip",
        "license": "MIT",
        "kind": "adapter",
        "available": _PAPERCLIP_AVAILABLE,
        "load_error": _PAPERCLIP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paperclip_available",
            "paperclip_memory_add",
            "paperclip_memory_search",
        ],
    }


__all__ = [
    "is_paperclip_available",
    "paperclip_memory_add",
    "paperclip_memory_search",
    "paperclip_get_info",
]

if _PAPERCLIP_AVAILABLE:
    _logger.info("paperclip adapter configured")
else:
    _logger.debug("paperclip adapter not configured")
