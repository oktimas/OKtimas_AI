"""md integration for OKTIMAS.

md (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/doocs/md

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MD_URL',)
_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MD_ENDPOINT = _val
        break
_MD_AVAILABLE = bool(_MD_ENDPOINT)
_MD_IMPORT_ERROR = None if _MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the md adapter"
)


_logger = logging.getLogger("oktimas.md")


def is_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MD_AVAILABLE


def md_memory_add(text: str, namespace: str = "md") -> str:
    """Store a note in the OKTIMAS memory layer under the md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def md_memory_search(query: str, namespace: str = "md", k: int = 3) -> list:
    """Search OKTIMAS memory for md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def md_get_info() -> dict:
    """Return md integration info for discovery/registry."""
    return {
        "name": "md",
        "repo": "https://github.com/doocs/md",
        "license": "unverified",
        "kind": "adapter",
        "available": _MD_AVAILABLE,
        "load_error": _MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_md_available",
            "md_memory_add",
            "md_memory_search",
        ],
    }


__all__ = [
    "is_md_available",
    "md_memory_add",
    "md_memory_search",
    "md_get_info",
]

if _MD_AVAILABLE:
    _logger.info("md adapter configured")
else:
    _logger.debug("md adapter not configured")
