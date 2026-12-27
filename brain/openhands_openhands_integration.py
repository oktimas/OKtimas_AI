"""OpenHands integration for OKTIMAS.

OpenHands (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openhands/openhands

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENHANDS_OPENHANDS_URL',)
_OPENHANDS_OPENHANDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENHANDS_OPENHANDS_ENDPOINT = _val
        break
_OPENHANDS_OPENHANDS_AVAILABLE = bool(_OPENHANDS_OPENHANDS_ENDPOINT)
_OPENHANDS_OPENHANDS_IMPORT_ERROR = None if _OPENHANDS_OPENHANDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenHands adapter"
)


_logger = logging.getLogger("oktimas.openhands_openhands")


def is_openhands_openhands_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENHANDS_OPENHANDS_AVAILABLE


def openhands_openhands_memory_add(text: str, namespace: str = "openhands_openhands") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenHands namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openhands_openhands_memory_search(query: str, namespace: str = "openhands_openhands", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenHands notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openhands_openhands_get_info() -> dict:
    """Return OpenHands integration info for discovery/registry."""
    return {
        "name": "OpenHands",
        "repo": "https://github.com/openhands/openhands",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENHANDS_OPENHANDS_AVAILABLE,
        "load_error": _OPENHANDS_OPENHANDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openhands_openhands_available",
            "openhands_openhands_memory_add",
            "openhands_openhands_memory_search",
        ],
    }


__all__ = [
    "is_openhands_openhands_available",
    "openhands_openhands_memory_add",
    "openhands_openhands_memory_search",
    "openhands_openhands_get_info",
]

if _OPENHANDS_OPENHANDS_AVAILABLE:
    _logger.info("OpenHands adapter configured")
else:
    _logger.debug("OpenHands adapter not configured")
