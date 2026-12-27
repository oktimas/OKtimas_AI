"""ALOHA integration for OKTIMAS.

ALOHA (unverified) [516] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tonyzhaozh/aloha

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALOHA_URL',)
_ALOHA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALOHA_ENDPOINT = _val
        break
_ALOHA_AVAILABLE = bool(_ALOHA_ENDPOINT)
_ALOHA_IMPORT_ERROR = None if _ALOHA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ALOHA adapter"
)


_logger = logging.getLogger("oktimas.aloha")


def is_aloha_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALOHA_AVAILABLE


def aloha_memory_add(text: str, namespace: str = "aloha") -> str:
    """Store a note in the OKTIMAS memory layer under the ALOHA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aloha_memory_search(query: str, namespace: str = "aloha", k: int = 3) -> list:
    """Search OKTIMAS memory for ALOHA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aloha_get_info() -> dict:
    """Return ALOHA integration info for discovery/registry."""
    return {
        "name": "ALOHA",
        "repo": "https://github.com/tonyzhaozh/aloha",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALOHA_AVAILABLE,
        "load_error": _ALOHA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aloha_available",
            "aloha_memory_add",
            "aloha_memory_search",
        ],
    }


__all__ = [
    "is_aloha_available",
    "aloha_memory_add",
    "aloha_memory_search",
    "aloha_get_info",
]

if _ALOHA_AVAILABLE:
    _logger.info("ALOHA adapter configured")
else:
    _logger.debug("ALOHA adapter not configured")
