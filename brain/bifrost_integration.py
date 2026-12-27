"""Bifrost integration for OKTIMAS.

Bifrost (unverified) [239] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/maximhq/bifrost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIFROST_URL',)
_BIFROST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIFROST_ENDPOINT = _val
        break
_BIFROST_AVAILABLE = bool(_BIFROST_ENDPOINT)
_BIFROST_IMPORT_ERROR = None if _BIFROST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bifrost adapter"
)


_logger = logging.getLogger("oktimas.bifrost")


def is_bifrost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIFROST_AVAILABLE


def bifrost_memory_add(text: str, namespace: str = "bifrost") -> str:
    """Store a note in the OKTIMAS memory layer under the Bifrost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bifrost_memory_search(query: str, namespace: str = "bifrost", k: int = 3) -> list:
    """Search OKTIMAS memory for Bifrost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bifrost_get_info() -> dict:
    """Return Bifrost integration info for discovery/registry."""
    return {
        "name": "Bifrost",
        "repo": "https://github.com/maximhq/bifrost",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIFROST_AVAILABLE,
        "load_error": _BIFROST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bifrost_available",
            "bifrost_memory_add",
            "bifrost_memory_search",
        ],
    }


__all__ = [
    "is_bifrost_available",
    "bifrost_memory_add",
    "bifrost_memory_search",
    "bifrost_get_info",
]

if _BIFROST_AVAILABLE:
    _logger.info("Bifrost adapter configured")
else:
    _logger.debug("Bifrost adapter not configured")
