"""ix integration for OKTIMAS.

ix (MIT) [44] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kreneskyp/ix

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IX_URL',)
_IX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IX_ENDPOINT = _val
        break
_IX_AVAILABLE = bool(_IX_ENDPOINT)
_IX_IMPORT_ERROR = None if _IX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ix adapter"
)


_logger = logging.getLogger("oktimas.ix")


def is_ix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IX_AVAILABLE


def ix_memory_add(text: str, namespace: str = "ix") -> str:
    """Store a note in the OKTIMAS memory layer under the ix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ix_memory_search(query: str, namespace: str = "ix", k: int = 3) -> list:
    """Search OKTIMAS memory for ix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ix_get_info() -> dict:
    """Return ix integration info for discovery/registry."""
    return {
        "name": "ix",
        "repo": "https://github.com/kreneskyp/ix",
        "license": "MIT",
        "kind": "adapter",
        "available": _IX_AVAILABLE,
        "load_error": _IX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ix_available",
            "ix_memory_add",
            "ix_memory_search",
        ],
    }


__all__ = [
    "is_ix_available",
    "ix_memory_add",
    "ix_memory_search",
    "ix_get_info",
]

if _IX_AVAILABLE:
    _logger.info("ix adapter configured")
else:
    _logger.debug("ix adapter not configured")
