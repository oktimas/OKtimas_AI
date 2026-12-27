"""promptmap integration for OKTIMAS.

promptmap (unverified) [471] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/utkusen/promptmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROMPTMAP_URL',)
_PROMPTMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROMPTMAP_ENDPOINT = _val
        break
_PROMPTMAP_AVAILABLE = bool(_PROMPTMAP_ENDPOINT)
_PROMPTMAP_IMPORT_ERROR = None if _PROMPTMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the promptmap adapter"
)


_logger = logging.getLogger("oktimas.promptmap")


def is_promptmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROMPTMAP_AVAILABLE


def promptmap_memory_add(text: str, namespace: str = "promptmap") -> str:
    """Store a note in the OKTIMAS memory layer under the promptmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def promptmap_memory_search(query: str, namespace: str = "promptmap", k: int = 3) -> list:
    """Search OKTIMAS memory for promptmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def promptmap_get_info() -> dict:
    """Return promptmap integration info for discovery/registry."""
    return {
        "name": "promptmap",
        "repo": "https://github.com/utkusen/promptmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROMPTMAP_AVAILABLE,
        "load_error": _PROMPTMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_promptmap_available",
            "promptmap_memory_add",
            "promptmap_memory_search",
        ],
    }


__all__ = [
    "is_promptmap_available",
    "promptmap_memory_add",
    "promptmap_memory_search",
    "promptmap_get_info",
]

if _PROMPTMAP_AVAILABLE:
    _logger.info("promptmap adapter configured")
else:
    _logger.debug("promptmap adapter not configured")
