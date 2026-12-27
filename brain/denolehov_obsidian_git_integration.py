"""denolehov/obsidian-git integration for OKTIMAS.

denolehov/obsidian-git (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/denolehov/obsidian-git

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DENOLEHOV_OBSIDIAN_GIT_URL',)
_DENOLEHOV_OBSIDIAN_GIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DENOLEHOV_OBSIDIAN_GIT_ENDPOINT = _val
        break
_DENOLEHOV_OBSIDIAN_GIT_AVAILABLE = bool(_DENOLEHOV_OBSIDIAN_GIT_ENDPOINT)
_DENOLEHOV_OBSIDIAN_GIT_IMPORT_ERROR = None if _DENOLEHOV_OBSIDIAN_GIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the denolehov/obsidian-git adapter"
)


_logger = logging.getLogger("oktimas.denolehov_obsidian_git")


def is_denolehov_obsidian_git_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DENOLEHOV_OBSIDIAN_GIT_AVAILABLE


def denolehov_obsidian_git_memory_add(text: str, namespace: str = "denolehov_obsidian_git") -> str:
    """Store a note in the OKTIMAS memory layer under the denolehov/obsidian-git namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def denolehov_obsidian_git_memory_search(query: str, namespace: str = "denolehov_obsidian_git", k: int = 3) -> list:
    """Search OKTIMAS memory for denolehov/obsidian-git notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def denolehov_obsidian_git_get_info() -> dict:
    """Return denolehov/obsidian-git integration info for discovery/registry."""
    return {
        "name": "denolehov/obsidian-git",
        "repo": "https://github.com/denolehov/obsidian-git",
        "license": "unverified",
        "kind": "adapter",
        "available": _DENOLEHOV_OBSIDIAN_GIT_AVAILABLE,
        "load_error": _DENOLEHOV_OBSIDIAN_GIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_denolehov_obsidian_git_available",
            "denolehov_obsidian_git_memory_add",
            "denolehov_obsidian_git_memory_search",
        ],
    }


__all__ = [
    "is_denolehov_obsidian_git_available",
    "denolehov_obsidian_git_memory_add",
    "denolehov_obsidian_git_memory_search",
    "denolehov_obsidian_git_get_info",
]

if _DENOLEHOV_OBSIDIAN_GIT_AVAILABLE:
    _logger.info("denolehov/obsidian-git adapter configured")
else:
    _logger.debug("denolehov/obsidian-git adapter not configured")
