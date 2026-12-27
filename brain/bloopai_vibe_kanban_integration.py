"""vibe-kanban integration for OKTIMAS.

vibe-kanban (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bloopai/vibe-kanban

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BLOOPAI_VIBE_KANBAN_URL',)
_BLOOPAI_VIBE_KANBAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLOOPAI_VIBE_KANBAN_ENDPOINT = _val
        break
_BLOOPAI_VIBE_KANBAN_AVAILABLE = bool(_BLOOPAI_VIBE_KANBAN_ENDPOINT)
_BLOOPAI_VIBE_KANBAN_IMPORT_ERROR = None if _BLOOPAI_VIBE_KANBAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vibe-kanban adapter"
)


_logger = logging.getLogger("oktimas.bloopai_vibe_kanban")


def is_bloopai_vibe_kanban_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLOOPAI_VIBE_KANBAN_AVAILABLE


def bloopai_vibe_kanban_memory_add(text: str, namespace: str = "bloopai_vibe_kanban") -> str:
    """Store a note in the OKTIMAS memory layer under the vibe-kanban namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bloopai_vibe_kanban_memory_search(query: str, namespace: str = "bloopai_vibe_kanban", k: int = 3) -> list:
    """Search OKTIMAS memory for vibe-kanban notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bloopai_vibe_kanban_get_info() -> dict:
    """Return vibe-kanban integration info for discovery/registry."""
    return {
        "name": "vibe-kanban",
        "repo": "https://github.com/bloopai/vibe-kanban",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BLOOPAI_VIBE_KANBAN_AVAILABLE,
        "load_error": _BLOOPAI_VIBE_KANBAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bloopai_vibe_kanban_available",
            "bloopai_vibe_kanban_memory_add",
            "bloopai_vibe_kanban_memory_search",
        ],
    }


__all__ = [
    "is_bloopai_vibe_kanban_available",
    "bloopai_vibe_kanban_memory_add",
    "bloopai_vibe_kanban_memory_search",
    "bloopai_vibe_kanban_get_info",
]

if _BLOOPAI_VIBE_KANBAN_AVAILABLE:
    _logger.info("vibe-kanban adapter configured")
else:
    _logger.debug("vibe-kanban adapter not configured")
