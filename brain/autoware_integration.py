"""Autoware integration for OKTIMAS.

Autonomous driving stack (ROS 2).
https://github.com/autowarefoundation/autoware

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOWARE_DIR',)
_AUTOWARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOWARE_ENDPOINT = _val
        break
_AUTOWARE_AVAILABLE = bool(_AUTOWARE_ENDPOINT)
_AUTOWARE_IMPORT_ERROR = None if _AUTOWARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Autoware adapter"
)


_logger = logging.getLogger("oktimas.autoware")


def is_autoware_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOWARE_AVAILABLE


def autoware_memory_add(text: str, namespace: str = "autoware") -> str:
    """Store a note in the OKTIMAS memory layer under the Autoware namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoware_memory_search(query: str, namespace: str = "autoware", k: int = 3) -> list:
    """Search OKTIMAS memory for Autoware notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoware_get_info() -> dict:
    """Return Autoware integration info for discovery/registry."""
    return {
        "name": "Autoware",
        "repo": "https://github.com/autowarefoundation/autoware",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AUTOWARE_AVAILABLE,
        "load_error": _AUTOWARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoware_available",
            "autoware_memory_add",
            "autoware_memory_search",
        ],
    }


__all__ = [
    "is_autoware_available",
    "autoware_memory_add",
    "autoware_memory_search",
    "autoware_get_info",
]

if _AUTOWARE_AVAILABLE:
    _logger.info("Autoware adapter configured")
else:
    _logger.debug("Autoware adapter not configured")
