"""Git integration for OKTIMAS.

Git (unverified) [471] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/git/git

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIT_ENDPOINT = _val
        break
_GIT_AVAILABLE = bool(_GIT_ENDPOINT)
_GIT_IMPORT_ERROR = None if _GIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Git adapter"
)


_logger = logging.getLogger("oktimas.git")


def is_git_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIT_AVAILABLE


def git_memory_add(text: str, namespace: str = "git") -> str:
    """Store a note in the OKTIMAS memory layer under the Git namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def git_memory_search(query: str, namespace: str = "git", k: int = 3) -> list:
    """Search OKTIMAS memory for Git notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def git_get_info() -> dict:
    """Return Git integration info for discovery/registry."""
    return {
        "name": "Git",
        "repo": "https://github.com/git/git",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIT_AVAILABLE,
        "load_error": _GIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_git_available",
            "git_memory_add",
            "git_memory_search",
        ],
    }


__all__ = [
    "is_git_available",
    "git_memory_add",
    "git_memory_search",
    "git_get_info",
]

if _GIT_AVAILABLE:
    _logger.info("Git adapter configured")
else:
    _logger.debug("Git adapter not configured")
