"""Khoj integration for OKTIMAS.

Khoj (AGPL-3.0) [B93] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/khoj-ai/khoj

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KHOJ_URL',)
_KHOJ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KHOJ_ENDPOINT = _val
        break
_KHOJ_AVAILABLE = bool(_KHOJ_ENDPOINT)
_KHOJ_IMPORT_ERROR = None if _KHOJ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Khoj adapter"
)


_logger = logging.getLogger("oktimas.khoj")


def is_khoj_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KHOJ_AVAILABLE


def khoj_memory_add(text: str, namespace: str = "khoj") -> str:
    """Store a note in the OKTIMAS memory layer under the Khoj namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def khoj_memory_search(query: str, namespace: str = "khoj", k: int = 3) -> list:
    """Search OKTIMAS memory for Khoj notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def khoj_get_info() -> dict:
    """Return Khoj integration info for discovery/registry."""
    return {
        "name": "Khoj",
        "repo": "https://github.com/khoj-ai/khoj",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _KHOJ_AVAILABLE,
        "load_error": _KHOJ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_khoj_available",
            "khoj_memory_add",
            "khoj_memory_search",
        ],
    }


__all__ = [
    "is_khoj_available",
    "khoj_memory_add",
    "khoj_memory_search",
    "khoj_get_info",
]

if _KHOJ_AVAILABLE:
    _logger.info("Khoj adapter configured")
else:
    _logger.debug("Khoj adapter not configured")
