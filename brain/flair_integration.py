"""flair integration for OKTIMAS.

flair (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flairNLP/flair

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLAIR_URL',)
_FLAIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLAIR_ENDPOINT = _val
        break
_FLAIR_AVAILABLE = bool(_FLAIR_ENDPOINT)
_FLAIR_IMPORT_ERROR = None if _FLAIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the flair adapter"
)


_logger = logging.getLogger("oktimas.flair")


def is_flair_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLAIR_AVAILABLE


def flair_memory_add(text: str, namespace: str = "flair") -> str:
    """Store a note in the OKTIMAS memory layer under the flair namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flair_memory_search(query: str, namespace: str = "flair", k: int = 3) -> list:
    """Search OKTIMAS memory for flair notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flair_get_info() -> dict:
    """Return flair integration info for discovery/registry."""
    return {
        "name": "flair",
        "repo": "https://github.com/flairNLP/flair",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLAIR_AVAILABLE,
        "load_error": _FLAIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flair_available",
            "flair_memory_add",
            "flair_memory_search",
        ],
    }


__all__ = [
    "is_flair_available",
    "flair_memory_add",
    "flair_memory_search",
    "flair_get_info",
]

if _FLAIR_AVAILABLE:
    _logger.info("flair adapter configured")
else:
    _logger.debug("flair adapter not configured")
