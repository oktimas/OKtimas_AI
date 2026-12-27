"""vibe-vibe integration for OKTIMAS.

vibe-vibe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/vibe-vibe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIBE_VIBE_URL',)
_VIBE_VIBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIBE_VIBE_ENDPOINT = _val
        break
_VIBE_VIBE_AVAILABLE = bool(_VIBE_VIBE_ENDPOINT)
_VIBE_VIBE_IMPORT_ERROR = None if _VIBE_VIBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vibe-vibe adapter"
)


_logger = logging.getLogger("oktimas.vibe_vibe")


def is_vibe_vibe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIBE_VIBE_AVAILABLE


def vibe_vibe_memory_add(text: str, namespace: str = "vibe_vibe") -> str:
    """Store a note in the OKTIMAS memory layer under the vibe-vibe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vibe_vibe_memory_search(query: str, namespace: str = "vibe_vibe", k: int = 3) -> list:
    """Search OKTIMAS memory for vibe-vibe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vibe_vibe_get_info() -> dict:
    """Return vibe-vibe integration info for discovery/registry."""
    return {
        "name": "vibe-vibe",
        "repo": "https://github.com/datawhalechina/vibe-vibe",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIBE_VIBE_AVAILABLE,
        "load_error": _VIBE_VIBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vibe_vibe_available",
            "vibe_vibe_memory_add",
            "vibe_vibe_memory_search",
        ],
    }


__all__ = [
    "is_vibe_vibe_available",
    "vibe_vibe_memory_add",
    "vibe_vibe_memory_search",
    "vibe_vibe_get_info",
]

if _VIBE_VIBE_AVAILABLE:
    _logger.info("vibe-vibe adapter configured")
else:
    _logger.debug("vibe-vibe adapter not configured")
