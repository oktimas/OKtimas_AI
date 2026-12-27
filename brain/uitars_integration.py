"""UI-TARS integration for OKTIMAS.

UI-TARS (Apache-2.0) [B67] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/UI-TARS

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UITARS_DIR',)
_UITARS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UITARS_ENDPOINT = _val
        break
_UITARS_AVAILABLE = bool(_UITARS_ENDPOINT)
_UITARS_IMPORT_ERROR = None if _UITARS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UI-TARS adapter"
)


_logger = logging.getLogger("oktimas.uitars")


def is_uitars_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UITARS_AVAILABLE


def uitars_memory_add(text: str, namespace: str = "uitars") -> str:
    """Store a note in the OKTIMAS memory layer under the UI-TARS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uitars_memory_search(query: str, namespace: str = "uitars", k: int = 3) -> list:
    """Search OKTIMAS memory for UI-TARS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uitars_get_info() -> dict:
    """Return UI-TARS integration info for discovery/registry."""
    return {
        "name": "UI-TARS",
        "repo": "https://github.com/bytedance/UI-TARS",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _UITARS_AVAILABLE,
        "load_error": _UITARS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uitars_available",
            "uitars_memory_add",
            "uitars_memory_search",
        ],
    }


__all__ = [
    "is_uitars_available",
    "uitars_memory_add",
    "uitars_memory_search",
    "uitars_get_info",
]

if _UITARS_AVAILABLE:
    _logger.info("UI-TARS adapter configured")
else:
    _logger.debug("UI-TARS adapter not configured")
