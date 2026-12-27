"""Second Me integration for OKTIMAS.

Second Me (unverified) [305] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mindverse/Second-Me

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SECOND_ME_URL',)
_SECOND_ME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SECOND_ME_ENDPOINT = _val
        break
_SECOND_ME_AVAILABLE = bool(_SECOND_ME_ENDPOINT)
_SECOND_ME_IMPORT_ERROR = None if _SECOND_ME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Second Me adapter"
)


_logger = logging.getLogger("oktimas.second_me")


def is_second_me_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SECOND_ME_AVAILABLE


def second_me_memory_add(text: str, namespace: str = "second_me") -> str:
    """Store a note in the OKTIMAS memory layer under the Second Me namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def second_me_memory_search(query: str, namespace: str = "second_me", k: int = 3) -> list:
    """Search OKTIMAS memory for Second Me notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def second_me_get_info() -> dict:
    """Return Second Me integration info for discovery/registry."""
    return {
        "name": "Second Me",
        "repo": "https://github.com/mindverse/Second-Me",
        "license": "unverified",
        "kind": "adapter",
        "available": _SECOND_ME_AVAILABLE,
        "load_error": _SECOND_ME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_second_me_available",
            "second_me_memory_add",
            "second_me_memory_search",
        ],
    }


__all__ = [
    "is_second_me_available",
    "second_me_memory_add",
    "second_me_memory_search",
    "second_me_get_info",
]

if _SECOND_ME_AVAILABLE:
    _logger.info("Second Me adapter configured")
else:
    _logger.debug("Second Me adapter not configured")
