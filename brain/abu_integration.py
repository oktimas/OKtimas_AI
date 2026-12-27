"""abu integration for OKTIMAS.

abu (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bbfamily/abu

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ABU_URL',)
_ABU_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ABU_ENDPOINT = _val
        break
_ABU_AVAILABLE = bool(_ABU_ENDPOINT)
_ABU_IMPORT_ERROR = None if _ABU_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the abu adapter"
)


_logger = logging.getLogger("oktimas.abu")


def is_abu_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ABU_AVAILABLE


def abu_memory_add(text: str, namespace: str = "abu") -> str:
    """Store a note in the OKTIMAS memory layer under the abu namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def abu_memory_search(query: str, namespace: str = "abu", k: int = 3) -> list:
    """Search OKTIMAS memory for abu notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def abu_get_info() -> dict:
    """Return abu integration info for discovery/registry."""
    return {
        "name": "abu",
        "repo": "https://github.com/bbfamily/abu",
        "license": "unverified",
        "kind": "adapter",
        "available": _ABU_AVAILABLE,
        "load_error": _ABU_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_abu_available",
            "abu_memory_add",
            "abu_memory_search",
        ],
    }


__all__ = [
    "is_abu_available",
    "abu_memory_add",
    "abu_memory_search",
    "abu_get_info",
]

if _ABU_AVAILABLE:
    _logger.info("abu adapter configured")
else:
    _logger.debug("abu adapter not configured")
