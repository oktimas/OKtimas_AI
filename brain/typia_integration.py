"""typia integration for OKTIMAS.

typia (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samchon/typia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TYPIA_URL',)
_TYPIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYPIA_ENDPOINT = _val
        break
_TYPIA_AVAILABLE = bool(_TYPIA_ENDPOINT)
_TYPIA_IMPORT_ERROR = None if _TYPIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the typia adapter"
)


_logger = logging.getLogger("oktimas.typia")


def is_typia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYPIA_AVAILABLE


def typia_memory_add(text: str, namespace: str = "typia") -> str:
    """Store a note in the OKTIMAS memory layer under the typia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def typia_memory_search(query: str, namespace: str = "typia", k: int = 3) -> list:
    """Search OKTIMAS memory for typia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def typia_get_info() -> dict:
    """Return typia integration info for discovery/registry."""
    return {
        "name": "typia",
        "repo": "https://github.com/samchon/typia",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYPIA_AVAILABLE,
        "load_error": _TYPIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_typia_available",
            "typia_memory_add",
            "typia_memory_search",
        ],
    }


__all__ = [
    "is_typia_available",
    "typia_memory_add",
    "typia_memory_search",
    "typia_get_info",
]

if _TYPIA_AVAILABLE:
    _logger.info("typia adapter configured")
else:
    _logger.debug("typia adapter not configured")
