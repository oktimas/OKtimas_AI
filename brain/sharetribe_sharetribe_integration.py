"""sharetribe/sharetribe integration for OKTIMAS.

sharetribe/sharetribe (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sharetribe/sharetribe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHARETRIBE_SHARETRIBE_URL',)
_SHARETRIBE_SHARETRIBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHARETRIBE_SHARETRIBE_ENDPOINT = _val
        break
_SHARETRIBE_SHARETRIBE_AVAILABLE = bool(_SHARETRIBE_SHARETRIBE_ENDPOINT)
_SHARETRIBE_SHARETRIBE_IMPORT_ERROR = None if _SHARETRIBE_SHARETRIBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sharetribe/sharetribe adapter"
)


_logger = logging.getLogger("oktimas.sharetribe_sharetribe")


def is_sharetribe_sharetribe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHARETRIBE_SHARETRIBE_AVAILABLE


def sharetribe_sharetribe_memory_add(text: str, namespace: str = "sharetribe_sharetribe") -> str:
    """Store a note in the OKTIMAS memory layer under the sharetribe/sharetribe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sharetribe_sharetribe_memory_search(query: str, namespace: str = "sharetribe_sharetribe", k: int = 3) -> list:
    """Search OKTIMAS memory for sharetribe/sharetribe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sharetribe_sharetribe_get_info() -> dict:
    """Return sharetribe/sharetribe integration info for discovery/registry."""
    return {
        "name": "sharetribe/sharetribe",
        "repo": "https://github.com/sharetribe/sharetribe",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHARETRIBE_SHARETRIBE_AVAILABLE,
        "load_error": _SHARETRIBE_SHARETRIBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sharetribe_sharetribe_available",
            "sharetribe_sharetribe_memory_add",
            "sharetribe_sharetribe_memory_search",
        ],
    }


__all__ = [
    "is_sharetribe_sharetribe_available",
    "sharetribe_sharetribe_memory_add",
    "sharetribe_sharetribe_memory_search",
    "sharetribe_sharetribe_get_info",
]

if _SHARETRIBE_SHARETRIBE_AVAILABLE:
    _logger.info("sharetribe/sharetribe adapter configured")
else:
    _logger.debug("sharetribe/sharetribe adapter not configured")
