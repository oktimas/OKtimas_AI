"""Cherry Studio integration for OKTIMAS.

Cherry Studio (unverified) [313] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CherryHQ/cherry-studio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHERRY_STUDIO_URL',)
_CHERRY_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHERRY_STUDIO_ENDPOINT = _val
        break
_CHERRY_STUDIO_AVAILABLE = bool(_CHERRY_STUDIO_ENDPOINT)
_CHERRY_STUDIO_IMPORT_ERROR = None if _CHERRY_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cherry Studio adapter"
)


_logger = logging.getLogger("oktimas.cherry_studio")


def is_cherry_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHERRY_STUDIO_AVAILABLE


def cherry_studio_memory_add(text: str, namespace: str = "cherry_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the Cherry Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cherry_studio_memory_search(query: str, namespace: str = "cherry_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for Cherry Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cherry_studio_get_info() -> dict:
    """Return Cherry Studio integration info for discovery/registry."""
    return {
        "name": "Cherry Studio",
        "repo": "https://github.com/CherryHQ/cherry-studio",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHERRY_STUDIO_AVAILABLE,
        "load_error": _CHERRY_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cherry_studio_available",
            "cherry_studio_memory_add",
            "cherry_studio_memory_search",
        ],
    }


__all__ = [
    "is_cherry_studio_available",
    "cherry_studio_memory_add",
    "cherry_studio_memory_search",
    "cherry_studio_get_info",
]

if _CHERRY_STUDIO_AVAILABLE:
    _logger.info("Cherry Studio adapter configured")
else:
    _logger.debug("Cherry Studio adapter not configured")
