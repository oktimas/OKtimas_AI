"""Obsidian Copilot integration for OKTIMAS.

Obsidian Copilot (AGPL-3.0) [B97] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/logancyang/obsidian-copilot

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSIDIAN_COPILOT_DIR',)
_OBSIDIAN_COPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSIDIAN_COPILOT_ENDPOINT = _val
        break
_OBSIDIAN_COPILOT_AVAILABLE = bool(_OBSIDIAN_COPILOT_ENDPOINT)
_OBSIDIAN_COPILOT_IMPORT_ERROR = None if _OBSIDIAN_COPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Obsidian Copilot adapter"
)


_logger = logging.getLogger("oktimas.obsidian_copilot")


def is_obsidian_copilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSIDIAN_COPILOT_AVAILABLE


def obsidian_copilot_memory_add(text: str, namespace: str = "obsidian_copilot") -> str:
    """Store a note in the OKTIMAS memory layer under the Obsidian Copilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsidian_copilot_memory_search(query: str, namespace: str = "obsidian_copilot", k: int = 3) -> list:
    """Search OKTIMAS memory for Obsidian Copilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsidian_copilot_get_info() -> dict:
    """Return Obsidian Copilot integration info for discovery/registry."""
    return {
        "name": "Obsidian Copilot",
        "repo": "https://github.com/logancyang/obsidian-copilot",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _OBSIDIAN_COPILOT_AVAILABLE,
        "load_error": _OBSIDIAN_COPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsidian_copilot_available",
            "obsidian_copilot_memory_add",
            "obsidian_copilot_memory_search",
        ],
    }


__all__ = [
    "is_obsidian_copilot_available",
    "obsidian_copilot_memory_add",
    "obsidian_copilot_memory_search",
    "obsidian_copilot_get_info",
]

if _OBSIDIAN_COPILOT_AVAILABLE:
    _logger.info("Obsidian Copilot adapter configured")
else:
    _logger.debug("Obsidian Copilot adapter not configured")
