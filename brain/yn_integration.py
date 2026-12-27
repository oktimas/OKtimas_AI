"""yn integration for OKTIMAS.

yn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/purocean/yn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YN_URL',)
_YN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YN_ENDPOINT = _val
        break
_YN_AVAILABLE = bool(_YN_ENDPOINT)
_YN_IMPORT_ERROR = None if _YN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yn adapter"
)


_logger = logging.getLogger("oktimas.yn")


def is_yn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YN_AVAILABLE


def yn_memory_add(text: str, namespace: str = "yn") -> str:
    """Store a note in the OKTIMAS memory layer under the yn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yn_memory_search(query: str, namespace: str = "yn", k: int = 3) -> list:
    """Search OKTIMAS memory for yn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yn_get_info() -> dict:
    """Return yn integration info for discovery/registry."""
    return {
        "name": "yn",
        "repo": "https://github.com/purocean/yn",
        "license": "unverified",
        "kind": "adapter",
        "available": _YN_AVAILABLE,
        "load_error": _YN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yn_available",
            "yn_memory_add",
            "yn_memory_search",
        ],
    }


__all__ = [
    "is_yn_available",
    "yn_memory_add",
    "yn_memory_search",
    "yn_get_info",
]

if _YN_AVAILABLE:
    _logger.info("yn adapter configured")
else:
    _logger.debug("yn adapter not configured")
