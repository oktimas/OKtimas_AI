"""faraday integration for OKTIMAS.

faraday (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/infobyte/faraday

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FARADAY_URL',)
_FARADAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FARADAY_ENDPOINT = _val
        break
_FARADAY_AVAILABLE = bool(_FARADAY_ENDPOINT)
_FARADAY_IMPORT_ERROR = None if _FARADAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the faraday adapter"
)


_logger = logging.getLogger("oktimas.faraday")


def is_faraday_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FARADAY_AVAILABLE


def faraday_memory_add(text: str, namespace: str = "faraday") -> str:
    """Store a note in the OKTIMAS memory layer under the faraday namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def faraday_memory_search(query: str, namespace: str = "faraday", k: int = 3) -> list:
    """Search OKTIMAS memory for faraday notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def faraday_get_info() -> dict:
    """Return faraday integration info for discovery/registry."""
    return {
        "name": "faraday",
        "repo": "https://github.com/infobyte/faraday",
        "license": "unverified",
        "kind": "adapter",
        "available": _FARADAY_AVAILABLE,
        "load_error": _FARADAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_faraday_available",
            "faraday_memory_add",
            "faraday_memory_search",
        ],
    }


__all__ = [
    "is_faraday_available",
    "faraday_memory_add",
    "faraday_memory_search",
    "faraday_get_info",
]

if _FARADAY_AVAILABLE:
    _logger.info("faraday adapter configured")
else:
    _logger.debug("faraday adapter not configured")
