"""canboat/canboat integration for OKTIMAS.

canboat/canboat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/canboat/canboat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CANBOAT_CANBOAT_URL',)
_CANBOAT_CANBOAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CANBOAT_CANBOAT_ENDPOINT = _val
        break
_CANBOAT_CANBOAT_AVAILABLE = bool(_CANBOAT_CANBOAT_ENDPOINT)
_CANBOAT_CANBOAT_IMPORT_ERROR = None if _CANBOAT_CANBOAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the canboat/canboat adapter"
)


_logger = logging.getLogger("oktimas.canboat_canboat")


def is_canboat_canboat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CANBOAT_CANBOAT_AVAILABLE


def canboat_canboat_memory_add(text: str, namespace: str = "canboat_canboat") -> str:
    """Store a note in the OKTIMAS memory layer under the canboat/canboat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def canboat_canboat_memory_search(query: str, namespace: str = "canboat_canboat", k: int = 3) -> list:
    """Search OKTIMAS memory for canboat/canboat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def canboat_canboat_get_info() -> dict:
    """Return canboat/canboat integration info for discovery/registry."""
    return {
        "name": "canboat/canboat",
        "repo": "https://github.com/canboat/canboat",
        "license": "unverified",
        "kind": "adapter",
        "available": _CANBOAT_CANBOAT_AVAILABLE,
        "load_error": _CANBOAT_CANBOAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_canboat_canboat_available",
            "canboat_canboat_memory_add",
            "canboat_canboat_memory_search",
        ],
    }


__all__ = [
    "is_canboat_canboat_available",
    "canboat_canboat_memory_add",
    "canboat_canboat_memory_search",
    "canboat_canboat_get_info",
]

if _CANBOAT_CANBOAT_AVAILABLE:
    _logger.info("canboat/canboat adapter configured")
else:
    _logger.debug("canboat/canboat adapter not configured")
