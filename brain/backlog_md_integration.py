"""Backlog.md integration for OKTIMAS.

Backlog.md (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mrlesk/backlog.md

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BACKLOG_MD_URL',)
_BACKLOG_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BACKLOG_MD_ENDPOINT = _val
        break
_BACKLOG_MD_AVAILABLE = bool(_BACKLOG_MD_ENDPOINT)
_BACKLOG_MD_IMPORT_ERROR = None if _BACKLOG_MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Backlog.md adapter"
)


_logger = logging.getLogger("oktimas.backlog_md")


def is_backlog_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BACKLOG_MD_AVAILABLE


def backlog_md_memory_add(text: str, namespace: str = "backlog_md") -> str:
    """Store a note in the OKTIMAS memory layer under the Backlog.md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def backlog_md_memory_search(query: str, namespace: str = "backlog_md", k: int = 3) -> list:
    """Search OKTIMAS memory for Backlog.md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def backlog_md_get_info() -> dict:
    """Return Backlog.md integration info for discovery/registry."""
    return {
        "name": "Backlog.md",
        "repo": "https://github.com/mrlesk/backlog.md",
        "license": "unverified",
        "kind": "adapter",
        "available": _BACKLOG_MD_AVAILABLE,
        "load_error": _BACKLOG_MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_backlog_md_available",
            "backlog_md_memory_add",
            "backlog_md_memory_search",
        ],
    }


__all__ = [
    "is_backlog_md_available",
    "backlog_md_memory_add",
    "backlog_md_memory_search",
    "backlog_md_get_info",
]

if _BACKLOG_MD_AVAILABLE:
    _logger.info("Backlog.md adapter configured")
else:
    _logger.debug("Backlog.md adapter not configured")
