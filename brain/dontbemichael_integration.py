"""dontbemichael integration for OKTIMAS.

dontbemichael (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentvivekkumar/dontbemichael

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DONTBEMICHAEL_URL',)
_DONTBEMICHAEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DONTBEMICHAEL_ENDPOINT = _val
        break
_DONTBEMICHAEL_AVAILABLE = bool(_DONTBEMICHAEL_ENDPOINT)
_DONTBEMICHAEL_IMPORT_ERROR = None if _DONTBEMICHAEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dontbemichael adapter"
)


_logger = logging.getLogger("oktimas.dontbemichael")


def is_dontbemichael_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DONTBEMICHAEL_AVAILABLE


def dontbemichael_memory_add(text: str, namespace: str = "dontbemichael") -> str:
    """Store a note in the OKTIMAS memory layer under the dontbemichael namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dontbemichael_memory_search(query: str, namespace: str = "dontbemichael", k: int = 3) -> list:
    """Search OKTIMAS memory for dontbemichael notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dontbemichael_get_info() -> dict:
    """Return dontbemichael integration info for discovery/registry."""
    return {
        "name": "dontbemichael",
        "repo": "https://github.com/agentvivekkumar/dontbemichael",
        "license": "unverified",
        "kind": "adapter",
        "available": _DONTBEMICHAEL_AVAILABLE,
        "load_error": _DONTBEMICHAEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dontbemichael_available",
            "dontbemichael_memory_add",
            "dontbemichael_memory_search",
        ],
    }


__all__ = [
    "is_dontbemichael_available",
    "dontbemichael_memory_add",
    "dontbemichael_memory_search",
    "dontbemichael_get_info",
]

if _DONTBEMICHAEL_AVAILABLE:
    _logger.info("dontbemichael adapter configured")
else:
    _logger.debug("dontbemichael adapter not configured")
