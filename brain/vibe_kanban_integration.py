"""Vibe Kanban integration for OKTIMAS.

Vibe Kanban (unverified) [304] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/BloopAI/vibe-kanban

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIBE_KANBAN_URL',)
_VIBE_KANBAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIBE_KANBAN_ENDPOINT = _val
        break
_VIBE_KANBAN_AVAILABLE = bool(_VIBE_KANBAN_ENDPOINT)
_VIBE_KANBAN_IMPORT_ERROR = None if _VIBE_KANBAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Vibe Kanban adapter"
)


_logger = logging.getLogger("oktimas.vibe_kanban")


def is_vibe_kanban_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIBE_KANBAN_AVAILABLE


def vibe_kanban_memory_add(text: str, namespace: str = "vibe_kanban") -> str:
    """Store a note in the OKTIMAS memory layer under the Vibe Kanban namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vibe_kanban_memory_search(query: str, namespace: str = "vibe_kanban", k: int = 3) -> list:
    """Search OKTIMAS memory for Vibe Kanban notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vibe_kanban_get_info() -> dict:
    """Return Vibe Kanban integration info for discovery/registry."""
    return {
        "name": "Vibe Kanban",
        "repo": "https://github.com/BloopAI/vibe-kanban",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIBE_KANBAN_AVAILABLE,
        "load_error": _VIBE_KANBAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vibe_kanban_available",
            "vibe_kanban_memory_add",
            "vibe_kanban_memory_search",
        ],
    }


__all__ = [
    "is_vibe_kanban_available",
    "vibe_kanban_memory_add",
    "vibe_kanban_memory_search",
    "vibe_kanban_get_info",
]

if _VIBE_KANBAN_AVAILABLE:
    _logger.info("Vibe Kanban adapter configured")
else:
    _logger.debug("Vibe Kanban adapter not configured")
