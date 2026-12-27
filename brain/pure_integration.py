"""pure integration for OKTIMAS.

pure (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sindresorhus/pure

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PURE_URL',)
_PURE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PURE_ENDPOINT = _val
        break
_PURE_AVAILABLE = bool(_PURE_ENDPOINT)
_PURE_IMPORT_ERROR = None if _PURE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pure adapter"
)


_logger = logging.getLogger("oktimas.pure")


def is_pure_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PURE_AVAILABLE


def pure_memory_add(text: str, namespace: str = "pure") -> str:
    """Store a note in the OKTIMAS memory layer under the pure namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pure_memory_search(query: str, namespace: str = "pure", k: int = 3) -> list:
    """Search OKTIMAS memory for pure notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pure_get_info() -> dict:
    """Return pure integration info for discovery/registry."""
    return {
        "name": "pure",
        "repo": "https://github.com/sindresorhus/pure",
        "license": "unverified",
        "kind": "adapter",
        "available": _PURE_AVAILABLE,
        "load_error": _PURE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pure_available",
            "pure_memory_add",
            "pure_memory_search",
        ],
    }


__all__ = [
    "is_pure_available",
    "pure_memory_add",
    "pure_memory_search",
    "pure_get_info",
]

if _PURE_AVAILABLE:
    _logger.info("pure adapter configured")
else:
    _logger.debug("pure adapter not configured")
