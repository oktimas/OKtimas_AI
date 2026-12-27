"""meshmuse integration for OKTIMAS.

meshmuse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/liebridunin1973/meshmuse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MESHMUSE_URL',)
_MESHMUSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MESHMUSE_ENDPOINT = _val
        break
_MESHMUSE_AVAILABLE = bool(_MESHMUSE_ENDPOINT)
_MESHMUSE_IMPORT_ERROR = None if _MESHMUSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the meshmuse adapter"
)


_logger = logging.getLogger("oktimas.meshmuse")


def is_meshmuse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MESHMUSE_AVAILABLE


def meshmuse_memory_add(text: str, namespace: str = "meshmuse") -> str:
    """Store a note in the OKTIMAS memory layer under the meshmuse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meshmuse_memory_search(query: str, namespace: str = "meshmuse", k: int = 3) -> list:
    """Search OKTIMAS memory for meshmuse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meshmuse_get_info() -> dict:
    """Return meshmuse integration info for discovery/registry."""
    return {
        "name": "meshmuse",
        "repo": "https://github.com/liebridunin1973/meshmuse",
        "license": "unverified",
        "kind": "adapter",
        "available": _MESHMUSE_AVAILABLE,
        "load_error": _MESHMUSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meshmuse_available",
            "meshmuse_memory_add",
            "meshmuse_memory_search",
        ],
    }


__all__ = [
    "is_meshmuse_available",
    "meshmuse_memory_add",
    "meshmuse_memory_search",
    "meshmuse_get_info",
]

if _MESHMUSE_AVAILABLE:
    _logger.info("meshmuse adapter configured")
else:
    _logger.debug("meshmuse adapter not configured")
