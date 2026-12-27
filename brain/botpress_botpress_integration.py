"""botpress integration for OKTIMAS.

botpress (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/botpress/botpress

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BOTPRESS_BOTPRESS_URL',)
_BOTPRESS_BOTPRESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BOTPRESS_BOTPRESS_ENDPOINT = _val
        break
_BOTPRESS_BOTPRESS_AVAILABLE = bool(_BOTPRESS_BOTPRESS_ENDPOINT)
_BOTPRESS_BOTPRESS_IMPORT_ERROR = None if _BOTPRESS_BOTPRESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the botpress adapter"
)


_logger = logging.getLogger("oktimas.botpress_botpress")


def is_botpress_botpress_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BOTPRESS_BOTPRESS_AVAILABLE


def botpress_botpress_memory_add(text: str, namespace: str = "botpress_botpress") -> str:
    """Store a note in the OKTIMAS memory layer under the botpress namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def botpress_botpress_memory_search(query: str, namespace: str = "botpress_botpress", k: int = 3) -> list:
    """Search OKTIMAS memory for botpress notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def botpress_botpress_get_info() -> dict:
    """Return botpress integration info for discovery/registry."""
    return {
        "name": "botpress",
        "repo": "https://github.com/botpress/botpress",
        "license": "MIT",
        "kind": "adapter",
        "available": _BOTPRESS_BOTPRESS_AVAILABLE,
        "load_error": _BOTPRESS_BOTPRESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_botpress_botpress_available",
            "botpress_botpress_memory_add",
            "botpress_botpress_memory_search",
        ],
    }


__all__ = [
    "is_botpress_botpress_available",
    "botpress_botpress_memory_add",
    "botpress_botpress_memory_search",
    "botpress_botpress_get_info",
]

if _BOTPRESS_BOTPRESS_AVAILABLE:
    _logger.info("botpress adapter configured")
else:
    _logger.debug("botpress adapter not configured")
