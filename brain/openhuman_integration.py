"""openhuman integration for OKTIMAS.

openhuman (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tinyhumansai/openhuman

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENHUMAN_URL',)
_OPENHUMAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENHUMAN_ENDPOINT = _val
        break
_OPENHUMAN_AVAILABLE = bool(_OPENHUMAN_ENDPOINT)
_OPENHUMAN_IMPORT_ERROR = None if _OPENHUMAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openhuman adapter"
)


_logger = logging.getLogger("oktimas.openhuman")


def is_openhuman_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENHUMAN_AVAILABLE


def openhuman_memory_add(text: str, namespace: str = "openhuman") -> str:
    """Store a note in the OKTIMAS memory layer under the openhuman namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openhuman_memory_search(query: str, namespace: str = "openhuman", k: int = 3) -> list:
    """Search OKTIMAS memory for openhuman notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openhuman_get_info() -> dict:
    """Return openhuman integration info for discovery/registry."""
    return {
        "name": "openhuman",
        "repo": "https://github.com/tinyhumansai/openhuman",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENHUMAN_AVAILABLE,
        "load_error": _OPENHUMAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openhuman_available",
            "openhuman_memory_add",
            "openhuman_memory_search",
        ],
    }


__all__ = [
    "is_openhuman_available",
    "openhuman_memory_add",
    "openhuman_memory_search",
    "openhuman_get_info",
]

if _OPENHUMAN_AVAILABLE:
    _logger.info("openhuman adapter configured")
else:
    _logger.debug("openhuman adapter not configured")
