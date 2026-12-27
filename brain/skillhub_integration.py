"""skillhub integration for OKTIMAS.

skillhub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iflytek/skillhub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKILLHUB_URL',)
_SKILLHUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKILLHUB_ENDPOINT = _val
        break
_SKILLHUB_AVAILABLE = bool(_SKILLHUB_ENDPOINT)
_SKILLHUB_IMPORT_ERROR = None if _SKILLHUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skillhub adapter"
)


_logger = logging.getLogger("oktimas.skillhub")


def is_skillhub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKILLHUB_AVAILABLE


def skillhub_memory_add(text: str, namespace: str = "skillhub") -> str:
    """Store a note in the OKTIMAS memory layer under the skillhub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skillhub_memory_search(query: str, namespace: str = "skillhub", k: int = 3) -> list:
    """Search OKTIMAS memory for skillhub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skillhub_get_info() -> dict:
    """Return skillhub integration info for discovery/registry."""
    return {
        "name": "skillhub",
        "repo": "https://github.com/iflytek/skillhub",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKILLHUB_AVAILABLE,
        "load_error": _SKILLHUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skillhub_available",
            "skillhub_memory_add",
            "skillhub_memory_search",
        ],
    }


__all__ = [
    "is_skillhub_available",
    "skillhub_memory_add",
    "skillhub_memory_search",
    "skillhub_get_info",
]

if _SKILLHUB_AVAILABLE:
    _logger.info("skillhub adapter configured")
else:
    _logger.debug("skillhub adapter not configured")
