"""openmotion integration for OKTIMAS.

openmotion (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nexu-io/openmotion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMOTION_URL',)
_OPENMOTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMOTION_ENDPOINT = _val
        break
_OPENMOTION_AVAILABLE = bool(_OPENMOTION_ENDPOINT)
_OPENMOTION_IMPORT_ERROR = None if _OPENMOTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openmotion adapter"
)


_logger = logging.getLogger("oktimas.openmotion")


def is_openmotion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMOTION_AVAILABLE


def openmotion_memory_add(text: str, namespace: str = "openmotion") -> str:
    """Store a note in the OKTIMAS memory layer under the openmotion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmotion_memory_search(query: str, namespace: str = "openmotion", k: int = 3) -> list:
    """Search OKTIMAS memory for openmotion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmotion_get_info() -> dict:
    """Return openmotion integration info for discovery/registry."""
    return {
        "name": "openmotion",
        "repo": "https://github.com/nexu-io/openmotion",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMOTION_AVAILABLE,
        "load_error": _OPENMOTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmotion_available",
            "openmotion_memory_add",
            "openmotion_memory_search",
        ],
    }


__all__ = [
    "is_openmotion_available",
    "openmotion_memory_add",
    "openmotion_memory_search",
    "openmotion_get_info",
]

if _OPENMOTION_AVAILABLE:
    _logger.info("openmotion adapter configured")
else:
    _logger.debug("openmotion adapter not configured")
