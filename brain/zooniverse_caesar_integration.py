"""zooniverse/caesar integration for OKTIMAS.

zooniverse/caesar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zooniverse/caesar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOONIVERSE_CAESAR_URL',)
_ZOONIVERSE_CAESAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOONIVERSE_CAESAR_ENDPOINT = _val
        break
_ZOONIVERSE_CAESAR_AVAILABLE = bool(_ZOONIVERSE_CAESAR_ENDPOINT)
_ZOONIVERSE_CAESAR_IMPORT_ERROR = None if _ZOONIVERSE_CAESAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zooniverse/caesar adapter"
)


_logger = logging.getLogger("oktimas.zooniverse_caesar")


def is_zooniverse_caesar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOONIVERSE_CAESAR_AVAILABLE


def zooniverse_caesar_memory_add(text: str, namespace: str = "zooniverse_caesar") -> str:
    """Store a note in the OKTIMAS memory layer under the zooniverse/caesar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zooniverse_caesar_memory_search(query: str, namespace: str = "zooniverse_caesar", k: int = 3) -> list:
    """Search OKTIMAS memory for zooniverse/caesar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zooniverse_caesar_get_info() -> dict:
    """Return zooniverse/caesar integration info for discovery/registry."""
    return {
        "name": "zooniverse/caesar",
        "repo": "https://github.com/zooniverse/caesar",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOONIVERSE_CAESAR_AVAILABLE,
        "load_error": _ZOONIVERSE_CAESAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zooniverse_caesar_available",
            "zooniverse_caesar_memory_add",
            "zooniverse_caesar_memory_search",
        ],
    }


__all__ = [
    "is_zooniverse_caesar_available",
    "zooniverse_caesar_memory_add",
    "zooniverse_caesar_memory_search",
    "zooniverse_caesar_get_info",
]

if _ZOONIVERSE_CAESAR_AVAILABLE:
    _logger.info("zooniverse/caesar adapter configured")
else:
    _logger.debug("zooniverse/caesar adapter not configured")
