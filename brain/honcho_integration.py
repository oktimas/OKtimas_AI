"""honcho integration for OKTIMAS.

honcho (AGPL-3.0) [53] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plastic-labs/honcho

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HONCHO_URL',)
_HONCHO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HONCHO_ENDPOINT = _val
        break
_HONCHO_AVAILABLE = bool(_HONCHO_ENDPOINT)
_HONCHO_IMPORT_ERROR = None if _HONCHO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the honcho adapter"
)


_logger = logging.getLogger("oktimas.honcho")


def is_honcho_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HONCHO_AVAILABLE


def honcho_memory_add(text: str, namespace: str = "honcho") -> str:
    """Store a note in the OKTIMAS memory layer under the honcho namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def honcho_memory_search(query: str, namespace: str = "honcho", k: int = 3) -> list:
    """Search OKTIMAS memory for honcho notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def honcho_get_info() -> dict:
    """Return honcho integration info for discovery/registry."""
    return {
        "name": "honcho",
        "repo": "https://github.com/plastic-labs/honcho",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _HONCHO_AVAILABLE,
        "load_error": _HONCHO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_honcho_available",
            "honcho_memory_add",
            "honcho_memory_search",
        ],
    }


__all__ = [
    "is_honcho_available",
    "honcho_memory_add",
    "honcho_memory_search",
    "honcho_get_info",
]

if _HONCHO_AVAILABLE:
    _logger.info("honcho adapter configured")
else:
    _logger.debug("honcho adapter not configured")
