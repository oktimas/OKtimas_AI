"""lutris/lutris integration for OKTIMAS.

lutris/lutris (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lutris/lutris

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LUTRIS_LUTRIS_URL',)
_LUTRIS_LUTRIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LUTRIS_LUTRIS_ENDPOINT = _val
        break
_LUTRIS_LUTRIS_AVAILABLE = bool(_LUTRIS_LUTRIS_ENDPOINT)
_LUTRIS_LUTRIS_IMPORT_ERROR = None if _LUTRIS_LUTRIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lutris/lutris adapter"
)


_logger = logging.getLogger("oktimas.lutris_lutris")


def is_lutris_lutris_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LUTRIS_LUTRIS_AVAILABLE


def lutris_lutris_memory_add(text: str, namespace: str = "lutris_lutris") -> str:
    """Store a note in the OKTIMAS memory layer under the lutris/lutris namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lutris_lutris_memory_search(query: str, namespace: str = "lutris_lutris", k: int = 3) -> list:
    """Search OKTIMAS memory for lutris/lutris notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lutris_lutris_get_info() -> dict:
    """Return lutris/lutris integration info for discovery/registry."""
    return {
        "name": "lutris/lutris",
        "repo": "https://github.com/lutris/lutris",
        "license": "unverified",
        "kind": "adapter",
        "available": _LUTRIS_LUTRIS_AVAILABLE,
        "load_error": _LUTRIS_LUTRIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lutris_lutris_available",
            "lutris_lutris_memory_add",
            "lutris_lutris_memory_search",
        ],
    }


__all__ = [
    "is_lutris_lutris_available",
    "lutris_lutris_memory_add",
    "lutris_lutris_memory_search",
    "lutris_lutris_get_info",
]

if _LUTRIS_LUTRIS_AVAILABLE:
    _logger.info("lutris/lutris adapter configured")
else:
    _logger.debug("lutris/lutris adapter not configured")
