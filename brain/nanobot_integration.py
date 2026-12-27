"""nanobot integration for OKTIMAS.

nanobot (MIT) [3] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HKUDS/nanobot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NANOBOT_URL',)
_NANOBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NANOBOT_ENDPOINT = _val
        break
_NANOBOT_AVAILABLE = bool(_NANOBOT_ENDPOINT)
_NANOBOT_IMPORT_ERROR = None if _NANOBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanobot adapter"
)


_logger = logging.getLogger("oktimas.nanobot")


def is_nanobot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NANOBOT_AVAILABLE


def nanobot_memory_add(text: str, namespace: str = "nanobot") -> str:
    """Store a note in the OKTIMAS memory layer under the nanobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nanobot_memory_search(query: str, namespace: str = "nanobot", k: int = 3) -> list:
    """Search OKTIMAS memory for nanobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nanobot_get_info() -> dict:
    """Return nanobot integration info for discovery/registry."""
    return {
        "name": "nanobot",
        "repo": "https://github.com/HKUDS/nanobot",
        "license": "MIT",
        "kind": "adapter",
        "available": _NANOBOT_AVAILABLE,
        "load_error": _NANOBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nanobot_available",
            "nanobot_memory_add",
            "nanobot_memory_search",
        ],
    }


__all__ = [
    "is_nanobot_available",
    "nanobot_memory_add",
    "nanobot_memory_search",
    "nanobot_get_info",
]

if _NANOBOT_AVAILABLE:
    _logger.info("nanobot adapter configured")
else:
    _logger.debug("nanobot adapter not configured")
