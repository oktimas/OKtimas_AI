"""OpenAPPA integration for OKTIMAS.

OpenAPPA (MIT) [132] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/archestra-ai/OpenAPPA

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAPPA_URL',)
_OPENAPPA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAPPA_ENDPOINT = _val
        break
_OPENAPPA_AVAILABLE = bool(_OPENAPPA_ENDPOINT)
_OPENAPPA_IMPORT_ERROR = None if _OPENAPPA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAPPA adapter"
)


_logger = logging.getLogger("oktimas.openappa")


def is_openappa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAPPA_AVAILABLE


def openappa_memory_add(text: str, namespace: str = "openappa") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAPPA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openappa_memory_search(query: str, namespace: str = "openappa", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAPPA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openappa_get_info() -> dict:
    """Return OpenAPPA integration info for discovery/registry."""
    return {
        "name": "OpenAPPA",
        "repo": "https://github.com/archestra-ai/OpenAPPA",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENAPPA_AVAILABLE,
        "load_error": _OPENAPPA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openappa_available",
            "openappa_memory_add",
            "openappa_memory_search",
        ],
    }


__all__ = [
    "is_openappa_available",
    "openappa_memory_add",
    "openappa_memory_search",
    "openappa_get_info",
]

if _OPENAPPA_AVAILABLE:
    _logger.info("OpenAPPA adapter configured")
else:
    _logger.debug("OpenAPPA adapter not configured")
