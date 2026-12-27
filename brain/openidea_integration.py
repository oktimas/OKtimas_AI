"""openidea integration for OKTIMAS.

openidea (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/l0ng-ai/openidea

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENIDEA_URL',)
_OPENIDEA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENIDEA_ENDPOINT = _val
        break
_OPENIDEA_AVAILABLE = bool(_OPENIDEA_ENDPOINT)
_OPENIDEA_IMPORT_ERROR = None if _OPENIDEA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openidea adapter"
)


_logger = logging.getLogger("oktimas.openidea")


def is_openidea_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENIDEA_AVAILABLE


def openidea_memory_add(text: str, namespace: str = "openidea") -> str:
    """Store a note in the OKTIMAS memory layer under the openidea namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openidea_memory_search(query: str, namespace: str = "openidea", k: int = 3) -> list:
    """Search OKTIMAS memory for openidea notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openidea_get_info() -> dict:
    """Return openidea integration info for discovery/registry."""
    return {
        "name": "openidea",
        "repo": "https://github.com/l0ng-ai/openidea",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENIDEA_AVAILABLE,
        "load_error": _OPENIDEA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openidea_available",
            "openidea_memory_add",
            "openidea_memory_search",
        ],
    }


__all__ = [
    "is_openidea_available",
    "openidea_memory_add",
    "openidea_memory_search",
    "openidea_get_info",
]

if _OPENIDEA_AVAILABLE:
    _logger.info("openidea adapter configured")
else:
    _logger.debug("openidea adapter not configured")
