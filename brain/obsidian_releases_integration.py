"""Obsidian integration for OKTIMAS.

Obsidian (unverified) [1059] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/obsidianmd/obsidian-releases

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OBSIDIAN_RELEASES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSIDIAN_RELEASES_ENDPOINT = _val
        break
_OBSIDIAN_RELEASES_AVAILABLE = bool(_OBSIDIAN_RELEASES_ENDPOINT)
_OBSIDIAN_RELEASES_IMPORT_ERROR = None if _OBSIDIAN_RELEASES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Obsidian adapter"
)


_logger = logging.getLogger("oktimas.obsidian_releases")


def is_obsidian_releases_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSIDIAN_RELEASES_AVAILABLE


def obsidian_releases_memory_add(text: str, namespace: str = "obsidian_releases") -> str:
    """Store a note in the OKTIMAS memory layer under the Obsidian namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obsidian_releases_memory_search(query: str, namespace: str = "obsidian_releases", k: int = 3) -> list:
    """Search OKTIMAS memory for Obsidian notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obsidian_releases_get_info() -> dict:
    """Return Obsidian integration info for discovery/registry."""
    return {
        "name": "Obsidian",
        "repo": "https://github.com/obsidianmd/obsidian-releases",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSIDIAN_RELEASES_AVAILABLE,
        "load_error": _OBSIDIAN_RELEASES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obsidian_releases_available",
            "obsidian_releases_memory_add",
            "obsidian_releases_memory_search",
        ],
    }


__all__ = [
    "is_obsidian_releases_available",
    "obsidian_releases_memory_add",
    "obsidian_releases_memory_search",
    "obsidian_releases_get_info",
]

if _OBSIDIAN_RELEASES_AVAILABLE:
    _logger.info("Obsidian adapter configured")
else:
    _logger.debug("Obsidian adapter not configured")
