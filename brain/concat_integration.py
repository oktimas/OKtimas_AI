"""Concat integration for OKTIMAS.

Concat (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jub0t/Concat

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONCAT_URL',)
_CONCAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONCAT_ENDPOINT = _val
        break
_CONCAT_AVAILABLE = bool(_CONCAT_ENDPOINT)
_CONCAT_IMPORT_ERROR = None if _CONCAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Concat adapter"
)


_logger = logging.getLogger("oktimas.concat")


def is_concat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONCAT_AVAILABLE


def concat_memory_add(text: str, namespace: str = "concat") -> str:
    """Store a note in the OKTIMAS memory layer under the Concat namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def concat_memory_search(query: str, namespace: str = "concat", k: int = 3) -> list:
    """Search OKTIMAS memory for Concat notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def concat_get_info() -> dict:
    """Return Concat integration info for discovery/registry."""
    return {
        "name": "Concat",
        "repo": "https://github.com/jub0t/Concat",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONCAT_AVAILABLE,
        "load_error": _CONCAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_concat_available",
            "concat_memory_add",
            "concat_memory_search",
        ],
    }


__all__ = [
    "is_concat_available",
    "concat_memory_add",
    "concat_memory_search",
    "concat_get_info",
]

if _CONCAT_AVAILABLE:
    _logger.info("Concat adapter configured")
else:
    _logger.debug("Concat adapter not configured")
