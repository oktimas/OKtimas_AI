"""trillian integration for OKTIMAS.

trillian (unverified) [1484] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/trillian

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRILLIAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRILLIAN_ENDPOINT = _val
        break
_TRILLIAN_AVAILABLE = bool(_TRILLIAN_ENDPOINT)
_TRILLIAN_IMPORT_ERROR = None if _TRILLIAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the trillian adapter"
)


_logger = logging.getLogger("oktimas.trillian")


def is_trillian_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRILLIAN_AVAILABLE


def trillian_memory_add(text: str, namespace: str = "trillian") -> str:
    """Store a note in the OKTIMAS memory layer under the trillian namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trillian_memory_search(query: str, namespace: str = "trillian", k: int = 3) -> list:
    """Search OKTIMAS memory for trillian notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trillian_get_info() -> dict:
    """Return trillian integration info for discovery/registry."""
    return {
        "name": "trillian",
        "repo": "https://github.com/google/trillian",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRILLIAN_AVAILABLE,
        "load_error": _TRILLIAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trillian_available",
            "trillian_memory_add",
            "trillian_memory_search",
        ],
    }


__all__ = [
    "is_trillian_available",
    "trillian_memory_add",
    "trillian_memory_search",
    "trillian_get_info",
]

if _TRILLIAN_AVAILABLE:
    _logger.info("trillian adapter configured")
else:
    _logger.debug("trillian adapter not configured")
