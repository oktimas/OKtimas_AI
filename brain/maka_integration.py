"""maka integration for OKTIMAS.

maka (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/maka

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAKA_URL',)
_MAKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAKA_ENDPOINT = _val
        break
_MAKA_AVAILABLE = bool(_MAKA_ENDPOINT)
_MAKA_IMPORT_ERROR = None if _MAKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the maka adapter"
)


_logger = logging.getLogger("oktimas.maka")


def is_maka_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAKA_AVAILABLE


def maka_memory_add(text: str, namespace: str = "maka") -> str:
    """Store a note in the OKTIMAS memory layer under the maka namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def maka_memory_search(query: str, namespace: str = "maka", k: int = 3) -> list:
    """Search OKTIMAS memory for maka notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def maka_get_info() -> dict:
    """Return maka integration info for discovery/registry."""
    return {
        "name": "maka",
        "repo": "https://github.com/apache/maka",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAKA_AVAILABLE,
        "load_error": _MAKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_maka_available",
            "maka_memory_add",
            "maka_memory_search",
        ],
    }


__all__ = [
    "is_maka_available",
    "maka_memory_add",
    "maka_memory_search",
    "maka_get_info",
]

if _MAKA_AVAILABLE:
    _logger.info("maka adapter configured")
else:
    _logger.debug("maka adapter not configured")
