"""UFO integration for OKTIMAS.

UFO (MIT) [B71] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/UFO

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UFO_DIR',)
_UFO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UFO_ENDPOINT = _val
        break
_UFO_AVAILABLE = bool(_UFO_ENDPOINT)
_UFO_IMPORT_ERROR = None if _UFO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the UFO adapter"
)


_logger = logging.getLogger("oktimas.ufo")


def is_ufo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UFO_AVAILABLE


def ufo_memory_add(text: str, namespace: str = "ufo") -> str:
    """Store a note in the OKTIMAS memory layer under the UFO namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ufo_memory_search(query: str, namespace: str = "ufo", k: int = 3) -> list:
    """Search OKTIMAS memory for UFO notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ufo_get_info() -> dict:
    """Return UFO integration info for discovery/registry."""
    return {
        "name": "UFO",
        "repo": "https://github.com/microsoft/UFO",
        "license": "MIT",
        "kind": "adapter",
        "available": _UFO_AVAILABLE,
        "load_error": _UFO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ufo_available",
            "ufo_memory_add",
            "ufo_memory_search",
        ],
    }


__all__ = [
    "is_ufo_available",
    "ufo_memory_add",
    "ufo_memory_search",
    "ufo_get_info",
]

if _UFO_AVAILABLE:
    _logger.info("UFO adapter configured")
else:
    _logger.debug("UFO adapter not configured")
