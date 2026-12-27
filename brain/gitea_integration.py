"""Gitea integration for OKTIMAS.

Gitea (unverified) [407] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/go-gitea/gitea

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GITEA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITEA_ENDPOINT = _val
        break
_GITEA_AVAILABLE = bool(_GITEA_ENDPOINT)
_GITEA_IMPORT_ERROR = None if _GITEA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Gitea adapter"
)


_logger = logging.getLogger("oktimas.gitea")


def is_gitea_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITEA_AVAILABLE


def gitea_memory_add(text: str, namespace: str = "gitea") -> str:
    """Store a note in the OKTIMAS memory layer under the Gitea namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gitea_memory_search(query: str, namespace: str = "gitea", k: int = 3) -> list:
    """Search OKTIMAS memory for Gitea notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gitea_get_info() -> dict:
    """Return Gitea integration info for discovery/registry."""
    return {
        "name": "Gitea",
        "repo": "https://github.com/go-gitea/gitea",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITEA_AVAILABLE,
        "load_error": _GITEA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gitea_available",
            "gitea_memory_add",
            "gitea_memory_search",
        ],
    }


__all__ = [
    "is_gitea_available",
    "gitea_memory_add",
    "gitea_memory_search",
    "gitea_get_info",
]

if _GITEA_AVAILABLE:
    _logger.info("Gitea adapter configured")
else:
    _logger.debug("Gitea adapter not configured")
