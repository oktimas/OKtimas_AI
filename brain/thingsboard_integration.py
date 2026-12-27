"""ThingsBoard integration for OKTIMAS.

ThingsBoard (unverified) [797] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thingsboard/thingsboard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_THINGSBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THINGSBOARD_ENDPOINT = _val
        break
_THINGSBOARD_AVAILABLE = bool(_THINGSBOARD_ENDPOINT)
_THINGSBOARD_IMPORT_ERROR = None if _THINGSBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ThingsBoard adapter"
)


_logger = logging.getLogger("oktimas.thingsboard")


def is_thingsboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THINGSBOARD_AVAILABLE


def thingsboard_memory_add(text: str, namespace: str = "thingsboard") -> str:
    """Store a note in the OKTIMAS memory layer under the ThingsBoard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thingsboard_memory_search(query: str, namespace: str = "thingsboard", k: int = 3) -> list:
    """Search OKTIMAS memory for ThingsBoard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thingsboard_get_info() -> dict:
    """Return ThingsBoard integration info for discovery/registry."""
    return {
        "name": "ThingsBoard",
        "repo": "https://github.com/thingsboard/thingsboard",
        "license": "unverified",
        "kind": "adapter",
        "available": _THINGSBOARD_AVAILABLE,
        "load_error": _THINGSBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thingsboard_available",
            "thingsboard_memory_add",
            "thingsboard_memory_search",
        ],
    }


__all__ = [
    "is_thingsboard_available",
    "thingsboard_memory_add",
    "thingsboard_memory_search",
    "thingsboard_get_info",
]

if _THINGSBOARD_AVAILABLE:
    _logger.info("ThingsBoard adapter configured")
else:
    _logger.debug("ThingsBoard adapter not configured")
