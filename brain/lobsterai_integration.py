"""LobsterAI integration for OKTIMAS.

LobsterAI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/netease-youdao/lobsterai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOBSTERAI_URL',)
_LOBSTERAI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOBSTERAI_ENDPOINT = _val
        break
_LOBSTERAI_AVAILABLE = bool(_LOBSTERAI_ENDPOINT)
_LOBSTERAI_IMPORT_ERROR = None if _LOBSTERAI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LobsterAI adapter"
)


_logger = logging.getLogger("oktimas.lobsterai")


def is_lobsterai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOBSTERAI_AVAILABLE


def lobsterai_memory_add(text: str, namespace: str = "lobsterai") -> str:
    """Store a note in the OKTIMAS memory layer under the LobsterAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lobsterai_memory_search(query: str, namespace: str = "lobsterai", k: int = 3) -> list:
    """Search OKTIMAS memory for LobsterAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lobsterai_get_info() -> dict:
    """Return LobsterAI integration info for discovery/registry."""
    return {
        "name": "LobsterAI",
        "repo": "https://github.com/netease-youdao/lobsterai",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOBSTERAI_AVAILABLE,
        "load_error": _LOBSTERAI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lobsterai_available",
            "lobsterai_memory_add",
            "lobsterai_memory_search",
        ],
    }


__all__ = [
    "is_lobsterai_available",
    "lobsterai_memory_add",
    "lobsterai_memory_search",
    "lobsterai_get_info",
]

if _LOBSTERAI_AVAILABLE:
    _logger.info("LobsterAI adapter configured")
else:
    _logger.debug("LobsterAI adapter not configured")
