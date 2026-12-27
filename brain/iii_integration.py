"""iii integration for OKTIMAS.

iii (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iii-hq/iii

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('III_URL',)
_III_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _III_ENDPOINT = _val
        break
_III_AVAILABLE = bool(_III_ENDPOINT)
_III_IMPORT_ERROR = None if _III_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iii adapter"
)


_logger = logging.getLogger("oktimas.iii")


def is_iii_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _III_AVAILABLE


def iii_memory_add(text: str, namespace: str = "iii") -> str:
    """Store a note in the OKTIMAS memory layer under the iii namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iii_memory_search(query: str, namespace: str = "iii", k: int = 3) -> list:
    """Search OKTIMAS memory for iii notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iii_get_info() -> dict:
    """Return iii integration info for discovery/registry."""
    return {
        "name": "iii",
        "repo": "https://github.com/iii-hq/iii",
        "license": "unverified",
        "kind": "adapter",
        "available": _III_AVAILABLE,
        "load_error": _III_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iii_available",
            "iii_memory_add",
            "iii_memory_search",
        ],
    }


__all__ = [
    "is_iii_available",
    "iii_memory_add",
    "iii_memory_search",
    "iii_get_info",
]

if _III_AVAILABLE:
    _logger.info("iii adapter configured")
else:
    _logger.debug("iii adapter not configured")
