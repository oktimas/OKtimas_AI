"""mindshub integration for OKTIMAS.

mindshub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mindsdb/mindshub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINDSHUB_URL',)
_MINDSHUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINDSHUB_ENDPOINT = _val
        break
_MINDSHUB_AVAILABLE = bool(_MINDSHUB_ENDPOINT)
_MINDSHUB_IMPORT_ERROR = None if _MINDSHUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mindshub adapter"
)


_logger = logging.getLogger("oktimas.mindshub")


def is_mindshub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINDSHUB_AVAILABLE


def mindshub_memory_add(text: str, namespace: str = "mindshub") -> str:
    """Store a note in the OKTIMAS memory layer under the mindshub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mindshub_memory_search(query: str, namespace: str = "mindshub", k: int = 3) -> list:
    """Search OKTIMAS memory for mindshub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mindshub_get_info() -> dict:
    """Return mindshub integration info for discovery/registry."""
    return {
        "name": "mindshub",
        "repo": "https://github.com/mindsdb/mindshub",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINDSHUB_AVAILABLE,
        "load_error": _MINDSHUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mindshub_available",
            "mindshub_memory_add",
            "mindshub_memory_search",
        ],
    }


__all__ = [
    "is_mindshub_available",
    "mindshub_memory_add",
    "mindshub_memory_search",
    "mindshub_get_info",
]

if _MINDSHUB_AVAILABLE:
    _logger.info("mindshub adapter configured")
else:
    _logger.debug("mindshub adapter not configured")
