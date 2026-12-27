"""the-djmaze/snappymail integration for OKTIMAS.

the-djmaze/snappymail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/the-djmaze/snappymail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THE_DJMAZE_SNAPPYMAIL_URL',)
_THE_DJMAZE_SNAPPYMAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THE_DJMAZE_SNAPPYMAIL_ENDPOINT = _val
        break
_THE_DJMAZE_SNAPPYMAIL_AVAILABLE = bool(_THE_DJMAZE_SNAPPYMAIL_ENDPOINT)
_THE_DJMAZE_SNAPPYMAIL_IMPORT_ERROR = None if _THE_DJMAZE_SNAPPYMAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the the-djmaze/snappymail adapter"
)


_logger = logging.getLogger("oktimas.the_djmaze_snappymail")


def is_the_djmaze_snappymail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THE_DJMAZE_SNAPPYMAIL_AVAILABLE


def the_djmaze_snappymail_memory_add(text: str, namespace: str = "the_djmaze_snappymail") -> str:
    """Store a note in the OKTIMAS memory layer under the the-djmaze/snappymail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def the_djmaze_snappymail_memory_search(query: str, namespace: str = "the_djmaze_snappymail", k: int = 3) -> list:
    """Search OKTIMAS memory for the-djmaze/snappymail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def the_djmaze_snappymail_get_info() -> dict:
    """Return the-djmaze/snappymail integration info for discovery/registry."""
    return {
        "name": "the-djmaze/snappymail",
        "repo": "https://github.com/the-djmaze/snappymail",
        "license": "unverified",
        "kind": "adapter",
        "available": _THE_DJMAZE_SNAPPYMAIL_AVAILABLE,
        "load_error": _THE_DJMAZE_SNAPPYMAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_the_djmaze_snappymail_available",
            "the_djmaze_snappymail_memory_add",
            "the_djmaze_snappymail_memory_search",
        ],
    }


__all__ = [
    "is_the_djmaze_snappymail_available",
    "the_djmaze_snappymail_memory_add",
    "the_djmaze_snappymail_memory_search",
    "the_djmaze_snappymail_get_info",
]

if _THE_DJMAZE_SNAPPYMAIL_AVAILABLE:
    _logger.info("the-djmaze/snappymail adapter configured")
else:
    _logger.debug("the-djmaze/snappymail adapter not configured")
