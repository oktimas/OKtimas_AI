"""gotty integration for OKTIMAS.

gotty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yudai/gotty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOTTY_URL',)
_GOTTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOTTY_ENDPOINT = _val
        break
_GOTTY_AVAILABLE = bool(_GOTTY_ENDPOINT)
_GOTTY_IMPORT_ERROR = None if _GOTTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gotty adapter"
)


_logger = logging.getLogger("oktimas.gotty")


def is_gotty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOTTY_AVAILABLE


def gotty_memory_add(text: str, namespace: str = "gotty") -> str:
    """Store a note in the OKTIMAS memory layer under the gotty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gotty_memory_search(query: str, namespace: str = "gotty", k: int = 3) -> list:
    """Search OKTIMAS memory for gotty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gotty_get_info() -> dict:
    """Return gotty integration info for discovery/registry."""
    return {
        "name": "gotty",
        "repo": "https://github.com/yudai/gotty",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOTTY_AVAILABLE,
        "load_error": _GOTTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gotty_available",
            "gotty_memory_add",
            "gotty_memory_search",
        ],
    }


__all__ = [
    "is_gotty_available",
    "gotty_memory_add",
    "gotty_memory_search",
    "gotty_get_info",
]

if _GOTTY_AVAILABLE:
    _logger.info("gotty adapter configured")
else:
    _logger.debug("gotty adapter not configured")
