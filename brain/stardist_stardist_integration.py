"""stardist/stardist integration for OKTIMAS.

stardist/stardist (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stardist/stardist

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STARDIST_STARDIST_URL',)
_STARDIST_STARDIST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STARDIST_STARDIST_ENDPOINT = _val
        break
_STARDIST_STARDIST_AVAILABLE = bool(_STARDIST_STARDIST_ENDPOINT)
_STARDIST_STARDIST_IMPORT_ERROR = None if _STARDIST_STARDIST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stardist/stardist adapter"
)


_logger = logging.getLogger("oktimas.stardist_stardist")


def is_stardist_stardist_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STARDIST_STARDIST_AVAILABLE


def stardist_stardist_memory_add(text: str, namespace: str = "stardist_stardist") -> str:
    """Store a note in the OKTIMAS memory layer under the stardist/stardist namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stardist_stardist_memory_search(query: str, namespace: str = "stardist_stardist", k: int = 3) -> list:
    """Search OKTIMAS memory for stardist/stardist notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stardist_stardist_get_info() -> dict:
    """Return stardist/stardist integration info for discovery/registry."""
    return {
        "name": "stardist/stardist",
        "repo": "https://github.com/stardist/stardist",
        "license": "unverified",
        "kind": "adapter",
        "available": _STARDIST_STARDIST_AVAILABLE,
        "load_error": _STARDIST_STARDIST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stardist_stardist_available",
            "stardist_stardist_memory_add",
            "stardist_stardist_memory_search",
        ],
    }


__all__ = [
    "is_stardist_stardist_available",
    "stardist_stardist_memory_add",
    "stardist_stardist_memory_search",
    "stardist_stardist_get_info",
]

if _STARDIST_STARDIST_AVAILABLE:
    _logger.info("stardist/stardist adapter configured")
else:
    _logger.debug("stardist/stardist adapter not configured")
