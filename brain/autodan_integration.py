"""AutoDAN integration for OKTIMAS.

AutoDAN (unverified) [475] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SheltonLiu-N/AutoDAN

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTODAN_URL',)
_AUTODAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTODAN_ENDPOINT = _val
        break
_AUTODAN_AVAILABLE = bool(_AUTODAN_ENDPOINT)
_AUTODAN_IMPORT_ERROR = None if _AUTODAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoDAN adapter"
)


_logger = logging.getLogger("oktimas.autodan")


def is_autodan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTODAN_AVAILABLE


def autodan_memory_add(text: str, namespace: str = "autodan") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoDAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autodan_memory_search(query: str, namespace: str = "autodan", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoDAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autodan_get_info() -> dict:
    """Return AutoDAN integration info for discovery/registry."""
    return {
        "name": "AutoDAN",
        "repo": "https://github.com/SheltonLiu-N/AutoDAN",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTODAN_AVAILABLE,
        "load_error": _AUTODAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autodan_available",
            "autodan_memory_add",
            "autodan_memory_search",
        ],
    }


__all__ = [
    "is_autodan_available",
    "autodan_memory_add",
    "autodan_memory_search",
    "autodan_get_info",
]

if _AUTODAN_AVAILABLE:
    _logger.info("AutoDAN adapter configured")
else:
    _logger.debug("AutoDAN adapter not configured")
