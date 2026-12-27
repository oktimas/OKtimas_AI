"""OpenAGI integration for OKTIMAS.

OpenAGI (MIT) [3] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agiresearch/OpenAGI

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAGI_URL',)
_OPENAGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAGI_ENDPOINT = _val
        break
_OPENAGI_AVAILABLE = bool(_OPENAGI_ENDPOINT)
_OPENAGI_IMPORT_ERROR = None if _OPENAGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenAGI adapter"
)


_logger = logging.getLogger("oktimas.openagi")


def is_openagi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAGI_AVAILABLE


def openagi_memory_add(text: str, namespace: str = "openagi") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenAGI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openagi_memory_search(query: str, namespace: str = "openagi", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenAGI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openagi_get_info() -> dict:
    """Return OpenAGI integration info for discovery/registry."""
    return {
        "name": "OpenAGI",
        "repo": "https://github.com/agiresearch/OpenAGI",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPENAGI_AVAILABLE,
        "load_error": _OPENAGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openagi_available",
            "openagi_memory_add",
            "openagi_memory_search",
        ],
    }


__all__ = [
    "is_openagi_available",
    "openagi_memory_add",
    "openagi_memory_search",
    "openagi_get_info",
]

if _OPENAGI_AVAILABLE:
    _logger.info("OpenAGI adapter configured")
else:
    _logger.debug("OpenAGI adapter not configured")
