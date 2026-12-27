"""openHAB integration for OKTIMAS.

openHAB (unverified) [802] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openhab/openhab-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENHAB_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENHAB_CORE_ENDPOINT = _val
        break
_OPENHAB_CORE_AVAILABLE = bool(_OPENHAB_CORE_ENDPOINT)
_OPENHAB_CORE_IMPORT_ERROR = None if _OPENHAB_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openHAB adapter"
)


_logger = logging.getLogger("oktimas.openhab_core")


def is_openhab_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENHAB_CORE_AVAILABLE


def openhab_core_memory_add(text: str, namespace: str = "openhab_core") -> str:
    """Store a note in the OKTIMAS memory layer under the openHAB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openhab_core_memory_search(query: str, namespace: str = "openhab_core", k: int = 3) -> list:
    """Search OKTIMAS memory for openHAB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openhab_core_get_info() -> dict:
    """Return openHAB integration info for discovery/registry."""
    return {
        "name": "openHAB",
        "repo": "https://github.com/openhab/openhab-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENHAB_CORE_AVAILABLE,
        "load_error": _OPENHAB_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openhab_core_available",
            "openhab_core_memory_add",
            "openhab_core_memory_search",
        ],
    }


__all__ = [
    "is_openhab_core_available",
    "openhab_core_memory_add",
    "openhab_core_memory_search",
    "openhab_core_get_info",
]

if _OPENHAB_CORE_AVAILABLE:
    _logger.info("openHAB adapter configured")
else:
    _logger.debug("openHAB adapter not configured")
