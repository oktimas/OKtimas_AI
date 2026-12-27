"""openplotter/openplotter integration for OKTIMAS.

openplotter/openplotter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openplotter/openplotter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPLOTTER_OPENPLOTTER_URL',)
_OPENPLOTTER_OPENPLOTTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPLOTTER_OPENPLOTTER_ENDPOINT = _val
        break
_OPENPLOTTER_OPENPLOTTER_AVAILABLE = bool(_OPENPLOTTER_OPENPLOTTER_ENDPOINT)
_OPENPLOTTER_OPENPLOTTER_IMPORT_ERROR = None if _OPENPLOTTER_OPENPLOTTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openplotter/openplotter adapter"
)


_logger = logging.getLogger("oktimas.openplotter_openplotter")


def is_openplotter_openplotter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPLOTTER_OPENPLOTTER_AVAILABLE


def openplotter_openplotter_memory_add(text: str, namespace: str = "openplotter_openplotter") -> str:
    """Store a note in the OKTIMAS memory layer under the openplotter/openplotter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openplotter_openplotter_memory_search(query: str, namespace: str = "openplotter_openplotter", k: int = 3) -> list:
    """Search OKTIMAS memory for openplotter/openplotter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openplotter_openplotter_get_info() -> dict:
    """Return openplotter/openplotter integration info for discovery/registry."""
    return {
        "name": "openplotter/openplotter",
        "repo": "https://github.com/openplotter/openplotter",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENPLOTTER_OPENPLOTTER_AVAILABLE,
        "load_error": _OPENPLOTTER_OPENPLOTTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openplotter_openplotter_available",
            "openplotter_openplotter_memory_add",
            "openplotter_openplotter_memory_search",
        ],
    }


__all__ = [
    "is_openplotter_openplotter_available",
    "openplotter_openplotter_memory_add",
    "openplotter_openplotter_memory_search",
    "openplotter_openplotter_get_info",
]

if _OPENPLOTTER_OPENPLOTTER_AVAILABLE:
    _logger.info("openplotter/openplotter adapter configured")
else:
    _logger.debug("openplotter/openplotter adapter not configured")
