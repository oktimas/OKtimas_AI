"""lenskit/lkpy integration for OKTIMAS.

lenskit/lkpy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lenskit/lkpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LENSKIT_LKPY_URL',)
_LENSKIT_LKPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LENSKIT_LKPY_ENDPOINT = _val
        break
_LENSKIT_LKPY_AVAILABLE = bool(_LENSKIT_LKPY_ENDPOINT)
_LENSKIT_LKPY_IMPORT_ERROR = None if _LENSKIT_LKPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lenskit/lkpy adapter"
)


_logger = logging.getLogger("oktimas.lenskit_lkpy")


def is_lenskit_lkpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LENSKIT_LKPY_AVAILABLE


def lenskit_lkpy_memory_add(text: str, namespace: str = "lenskit_lkpy") -> str:
    """Store a note in the OKTIMAS memory layer under the lenskit/lkpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lenskit_lkpy_memory_search(query: str, namespace: str = "lenskit_lkpy", k: int = 3) -> list:
    """Search OKTIMAS memory for lenskit/lkpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lenskit_lkpy_get_info() -> dict:
    """Return lenskit/lkpy integration info for discovery/registry."""
    return {
        "name": "lenskit/lkpy",
        "repo": "https://github.com/lenskit/lkpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _LENSKIT_LKPY_AVAILABLE,
        "load_error": _LENSKIT_LKPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lenskit_lkpy_available",
            "lenskit_lkpy_memory_add",
            "lenskit_lkpy_memory_search",
        ],
    }


__all__ = [
    "is_lenskit_lkpy_available",
    "lenskit_lkpy_memory_add",
    "lenskit_lkpy_memory_search",
    "lenskit_lkpy_get_info",
]

if _LENSKIT_LKPY_AVAILABLE:
    _logger.info("lenskit/lkpy adapter configured")
else:
    _logger.debug("lenskit/lkpy adapter not configured")
