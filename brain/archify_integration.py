"""archify integration for OKTIMAS.

archify (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tt-a1i/archify

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCHIFY_URL',)
_ARCHIFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCHIFY_ENDPOINT = _val
        break
_ARCHIFY_AVAILABLE = bool(_ARCHIFY_ENDPOINT)
_ARCHIFY_IMPORT_ERROR = None if _ARCHIFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the archify adapter"
)


_logger = logging.getLogger("oktimas.archify")


def is_archify_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCHIFY_AVAILABLE


def archify_memory_add(text: str, namespace: str = "archify") -> str:
    """Store a note in the OKTIMAS memory layer under the archify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def archify_memory_search(query: str, namespace: str = "archify", k: int = 3) -> list:
    """Search OKTIMAS memory for archify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def archify_get_info() -> dict:
    """Return archify integration info for discovery/registry."""
    return {
        "name": "archify",
        "repo": "https://github.com/tt-a1i/archify",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARCHIFY_AVAILABLE,
        "load_error": _ARCHIFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_archify_available",
            "archify_memory_add",
            "archify_memory_search",
        ],
    }


__all__ = [
    "is_archify_available",
    "archify_memory_add",
    "archify_memory_search",
    "archify_get_info",
]

if _ARCHIFY_AVAILABLE:
    _logger.info("archify adapter configured")
else:
    _logger.debug("archify adapter not configured")
