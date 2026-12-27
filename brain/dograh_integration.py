"""dograh integration for OKTIMAS.

dograh (unverified) [71] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dograh-hq/dograh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DOGRAH_URL',)
_DOGRAH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DOGRAH_ENDPOINT = _val
        break
_DOGRAH_AVAILABLE = bool(_DOGRAH_ENDPOINT)
_DOGRAH_IMPORT_ERROR = None if _DOGRAH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dograh adapter"
)


_logger = logging.getLogger("oktimas.dograh")


def is_dograh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DOGRAH_AVAILABLE


def dograh_memory_add(text: str, namespace: str = "dograh") -> str:
    """Store a note in the OKTIMAS memory layer under the dograh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dograh_memory_search(query: str, namespace: str = "dograh", k: int = 3) -> list:
    """Search OKTIMAS memory for dograh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dograh_get_info() -> dict:
    """Return dograh integration info for discovery/registry."""
    return {
        "name": "dograh",
        "repo": "https://github.com/dograh-hq/dograh",
        "license": "unverified",
        "kind": "adapter",
        "available": _DOGRAH_AVAILABLE,
        "load_error": _DOGRAH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dograh_available",
            "dograh_memory_add",
            "dograh_memory_search",
        ],
    }


__all__ = [
    "is_dograh_available",
    "dograh_memory_add",
    "dograh_memory_search",
    "dograh_get_info",
]

if _DOGRAH_AVAILABLE:
    _logger.info("dograh adapter configured")
else:
    _logger.debug("dograh adapter not configured")
