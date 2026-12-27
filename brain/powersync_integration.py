"""PowerSync integration for OKTIMAS.

PowerSync (unverified) [432] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/powersync-ja/powersync-service

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('POWERSYNC_URL',)
_POWERSYNC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _POWERSYNC_ENDPOINT = _val
        break
_POWERSYNC_AVAILABLE = bool(_POWERSYNC_ENDPOINT)
_POWERSYNC_IMPORT_ERROR = None if _POWERSYNC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PowerSync adapter"
)


_logger = logging.getLogger("oktimas.powersync")


def is_powersync_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _POWERSYNC_AVAILABLE


def powersync_memory_add(text: str, namespace: str = "powersync") -> str:
    """Store a note in the OKTIMAS memory layer under the PowerSync namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def powersync_memory_search(query: str, namespace: str = "powersync", k: int = 3) -> list:
    """Search OKTIMAS memory for PowerSync notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def powersync_get_info() -> dict:
    """Return PowerSync integration info for discovery/registry."""
    return {
        "name": "PowerSync",
        "repo": "https://github.com/powersync-ja/powersync-service",
        "license": "unverified",
        "kind": "adapter",
        "available": _POWERSYNC_AVAILABLE,
        "load_error": _POWERSYNC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_powersync_available",
            "powersync_memory_add",
            "powersync_memory_search",
        ],
    }


__all__ = [
    "is_powersync_available",
    "powersync_memory_add",
    "powersync_memory_search",
    "powersync_get_info",
]

if _POWERSYNC_AVAILABLE:
    _logger.info("PowerSync adapter configured")
else:
    _logger.debug("PowerSync adapter not configured")
