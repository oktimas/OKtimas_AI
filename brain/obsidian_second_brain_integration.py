"""obsidian-second-brain integration for OKTIMAS.

obsidian-second-brain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eugeniughelbur/obsidian-second-brain

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSIDIAN_SECOND_BRAIN_URL',)
_OBSIDIAN_SECOND_BRAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSIDIAN_SECOND_BRAIN_ENDPOINT = _val
        break
_OBSIDIAN_SECOND_BRAIN_AVAILABLE = bool(_OBSIDIAN_SECOND_BRAIN_ENDPOINT)
_OBSIDIAN_SECOND_BRAIN_IMPORT_ERROR = None if _OBSIDIAN_SECOND_BRAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obsidian-second-brain adapter"
)


_logger = logging.getLogger("oktimas.obsidian_second_brain")


def is_obsidian_second_brain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSIDIAN_SECOND_BRAIN_AVAILABLE


def obsidian_second_brain_memory_add(text: str, namespace: str = "obsidian_second_brain") -> str:
    """Store a note in the OKTIMAS memory layer under the obsidian-second-brain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsidian_second_brain_memory_search(query: str, namespace: str = "obsidian_second_brain", k: int = 3) -> list:
    """Search OKTIMAS memory for obsidian-second-brain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsidian_second_brain_get_info() -> dict:
    """Return obsidian-second-brain integration info for discovery/registry."""
    return {
        "name": "obsidian-second-brain",
        "repo": "https://github.com/eugeniughelbur/obsidian-second-brain",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSIDIAN_SECOND_BRAIN_AVAILABLE,
        "load_error": _OBSIDIAN_SECOND_BRAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsidian_second_brain_available",
            "obsidian_second_brain_memory_add",
            "obsidian_second_brain_memory_search",
        ],
    }


__all__ = [
    "is_obsidian_second_brain_available",
    "obsidian_second_brain_memory_add",
    "obsidian_second_brain_memory_search",
    "obsidian_second_brain_get_info",
]

if _OBSIDIAN_SECOND_BRAIN_AVAILABLE:
    _logger.info("obsidian-second-brain adapter configured")
else:
    _logger.debug("obsidian-second-brain adapter not configured")
