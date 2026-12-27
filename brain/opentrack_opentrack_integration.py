"""opentrack/opentrack integration for OKTIMAS.

opentrack/opentrack (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opentrack/opentrack

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENTRACK_OPENTRACK_URL',)
_OPENTRACK_OPENTRACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENTRACK_OPENTRACK_ENDPOINT = _val
        break
_OPENTRACK_OPENTRACK_AVAILABLE = bool(_OPENTRACK_OPENTRACK_ENDPOINT)
_OPENTRACK_OPENTRACK_IMPORT_ERROR = None if _OPENTRACK_OPENTRACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opentrack/opentrack adapter"
)


_logger = logging.getLogger("oktimas.opentrack_opentrack")


def is_opentrack_opentrack_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENTRACK_OPENTRACK_AVAILABLE


def opentrack_opentrack_memory_add(text: str, namespace: str = "opentrack_opentrack") -> str:
    """Store a note in the OKTIMAS memory layer under the opentrack/opentrack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opentrack_opentrack_memory_search(query: str, namespace: str = "opentrack_opentrack", k: int = 3) -> list:
    """Search OKTIMAS memory for opentrack/opentrack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opentrack_opentrack_get_info() -> dict:
    """Return opentrack/opentrack integration info for discovery/registry."""
    return {
        "name": "opentrack/opentrack",
        "repo": "https://github.com/opentrack/opentrack",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENTRACK_OPENTRACK_AVAILABLE,
        "load_error": _OPENTRACK_OPENTRACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opentrack_opentrack_available",
            "opentrack_opentrack_memory_add",
            "opentrack_opentrack_memory_search",
        ],
    }


__all__ = [
    "is_opentrack_opentrack_available",
    "opentrack_opentrack_memory_add",
    "opentrack_opentrack_memory_search",
    "opentrack_opentrack_get_info",
]

if _OPENTRACK_OPENTRACK_AVAILABLE:
    _logger.info("opentrack/opentrack adapter configured")
else:
    _logger.debug("opentrack/opentrack adapter not configured")
