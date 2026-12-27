"""whylogs integration for OKTIMAS.

whylogs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/whylabs/whylogs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHYLOGS_URL',)
_WHYLOGS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHYLOGS_ENDPOINT = _val
        break
_WHYLOGS_AVAILABLE = bool(_WHYLOGS_ENDPOINT)
_WHYLOGS_IMPORT_ERROR = None if _WHYLOGS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the whylogs adapter"
)


_logger = logging.getLogger("oktimas.whylogs")


def is_whylogs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHYLOGS_AVAILABLE


def whylogs_memory_add(text: str, namespace: str = "whylogs") -> str:
    """Store a note in the OKTIMAS memory layer under the whylogs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whylogs_memory_search(query: str, namespace: str = "whylogs", k: int = 3) -> list:
    """Search OKTIMAS memory for whylogs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whylogs_get_info() -> dict:
    """Return whylogs integration info for discovery/registry."""
    return {
        "name": "whylogs",
        "repo": "https://github.com/whylabs/whylogs",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHYLOGS_AVAILABLE,
        "load_error": _WHYLOGS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whylogs_available",
            "whylogs_memory_add",
            "whylogs_memory_search",
        ],
    }


__all__ = [
    "is_whylogs_available",
    "whylogs_memory_add",
    "whylogs_memory_search",
    "whylogs_get_info",
]

if _WHYLOGS_AVAILABLE:
    _logger.info("whylogs adapter configured")
else:
    _logger.debug("whylogs adapter not configured")
