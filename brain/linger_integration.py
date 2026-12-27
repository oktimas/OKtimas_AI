"""linger integration for OKTIMAS.

linger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simplexai-labs/linger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINGER_URL',)
_LINGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINGER_ENDPOINT = _val
        break
_LINGER_AVAILABLE = bool(_LINGER_ENDPOINT)
_LINGER_IMPORT_ERROR = None if _LINGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the linger adapter"
)


_logger = logging.getLogger("oktimas.linger")


def is_linger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINGER_AVAILABLE


def linger_memory_add(text: str, namespace: str = "linger") -> str:
    """Store a note in the OKTIMAS memory layer under the linger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linger_memory_search(query: str, namespace: str = "linger", k: int = 3) -> list:
    """Search OKTIMAS memory for linger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linger_get_info() -> dict:
    """Return linger integration info for discovery/registry."""
    return {
        "name": "linger",
        "repo": "https://github.com/simplexai-labs/linger",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINGER_AVAILABLE,
        "load_error": _LINGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linger_available",
            "linger_memory_add",
            "linger_memory_search",
        ],
    }


__all__ = [
    "is_linger_available",
    "linger_memory_add",
    "linger_memory_search",
    "linger_get_info",
]

if _LINGER_AVAILABLE:
    _logger.info("linger adapter configured")
else:
    _logger.debug("linger adapter not configured")
