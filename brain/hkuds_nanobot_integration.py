"""nanobot integration for OKTIMAS.

nanobot (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkuds/nanobot

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HKUDS_NANOBOT_URL',)
_HKUDS_NANOBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HKUDS_NANOBOT_ENDPOINT = _val
        break
_HKUDS_NANOBOT_AVAILABLE = bool(_HKUDS_NANOBOT_ENDPOINT)
_HKUDS_NANOBOT_IMPORT_ERROR = None if _HKUDS_NANOBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nanobot adapter"
)


_logger = logging.getLogger("oktimas.hkuds_nanobot")


def is_hkuds_nanobot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HKUDS_NANOBOT_AVAILABLE


def hkuds_nanobot_memory_add(text: str, namespace: str = "hkuds_nanobot") -> str:
    """Store a note in the OKTIMAS memory layer under the nanobot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hkuds_nanobot_memory_search(query: str, namespace: str = "hkuds_nanobot", k: int = 3) -> list:
    """Search OKTIMAS memory for nanobot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hkuds_nanobot_get_info() -> dict:
    """Return nanobot integration info for discovery/registry."""
    return {
        "name": "nanobot",
        "repo": "https://github.com/hkuds/nanobot",
        "license": "MIT",
        "kind": "adapter",
        "available": _HKUDS_NANOBOT_AVAILABLE,
        "load_error": _HKUDS_NANOBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hkuds_nanobot_available",
            "hkuds_nanobot_memory_add",
            "hkuds_nanobot_memory_search",
        ],
    }


__all__ = [
    "is_hkuds_nanobot_available",
    "hkuds_nanobot_memory_add",
    "hkuds_nanobot_memory_search",
    "hkuds_nanobot_get_info",
]

if _HKUDS_NANOBOT_AVAILABLE:
    _logger.info("nanobot adapter configured")
else:
    _logger.debug("nanobot adapter not configured")
