"""FATE integration for OKTIMAS.

FATE (unverified) [410] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FederatedAI/FATE

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FATE_URL',)
_FATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FATE_ENDPOINT = _val
        break
_FATE_AVAILABLE = bool(_FATE_ENDPOINT)
_FATE_IMPORT_ERROR = None if _FATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FATE adapter"
)


_logger = logging.getLogger("oktimas.fate")


def is_fate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FATE_AVAILABLE


def fate_memory_add(text: str, namespace: str = "fate") -> str:
    """Store a note in the OKTIMAS memory layer under the FATE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fate_memory_search(query: str, namespace: str = "fate", k: int = 3) -> list:
    """Search OKTIMAS memory for FATE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fate_get_info() -> dict:
    """Return FATE integration info for discovery/registry."""
    return {
        "name": "FATE",
        "repo": "https://github.com/FederatedAI/FATE",
        "license": "unverified",
        "kind": "adapter",
        "available": _FATE_AVAILABLE,
        "load_error": _FATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fate_available",
            "fate_memory_add",
            "fate_memory_search",
        ],
    }


__all__ = [
    "is_fate_available",
    "fate_memory_add",
    "fate_memory_search",
    "fate_get_info",
]

if _FATE_AVAILABLE:
    _logger.info("FATE adapter configured")
else:
    _logger.debug("FATE adapter not configured")
