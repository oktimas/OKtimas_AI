"""openinterpreter integration for OKTIMAS.

openinterpreter (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openinterpreter/openinterpreter

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENINTERPRETER_URL',)
_OPENINTERPRETER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENINTERPRETER_ENDPOINT = _val
        break
_OPENINTERPRETER_AVAILABLE = bool(_OPENINTERPRETER_ENDPOINT)
_OPENINTERPRETER_IMPORT_ERROR = None if _OPENINTERPRETER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openinterpreter adapter"
)


_logger = logging.getLogger("oktimas.openinterpreter")


def is_openinterpreter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENINTERPRETER_AVAILABLE


def openinterpreter_memory_add(text: str, namespace: str = "openinterpreter") -> str:
    """Store a note in the OKTIMAS memory layer under the openinterpreter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openinterpreter_memory_search(query: str, namespace: str = "openinterpreter", k: int = 3) -> list:
    """Search OKTIMAS memory for openinterpreter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openinterpreter_get_info() -> dict:
    """Return openinterpreter integration info for discovery/registry."""
    return {
        "name": "openinterpreter",
        "repo": "https://github.com/openinterpreter/openinterpreter",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENINTERPRETER_AVAILABLE,
        "load_error": _OPENINTERPRETER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openinterpreter_available",
            "openinterpreter_memory_add",
            "openinterpreter_memory_search",
        ],
    }


__all__ = [
    "is_openinterpreter_available",
    "openinterpreter_memory_add",
    "openinterpreter_memory_search",
    "openinterpreter_get_info",
]

if _OPENINTERPRETER_AVAILABLE:
    _logger.info("openinterpreter adapter configured")
else:
    _logger.debug("openinterpreter adapter not configured")
