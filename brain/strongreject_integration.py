"""StrongREJECT integration for OKTIMAS.

StrongREJECT (unverified) [481] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dsbowen/strong_reject

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STRONGREJECT_URL',)
_STRONGREJECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STRONGREJECT_ENDPOINT = _val
        break
_STRONGREJECT_AVAILABLE = bool(_STRONGREJECT_ENDPOINT)
_STRONGREJECT_IMPORT_ERROR = None if _STRONGREJECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StrongREJECT adapter"
)


_logger = logging.getLogger("oktimas.strongreject")


def is_strongreject_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STRONGREJECT_AVAILABLE


def strongreject_memory_add(text: str, namespace: str = "strongreject") -> str:
    """Store a note in the OKTIMAS memory layer under the StrongREJECT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def strongreject_memory_search(query: str, namespace: str = "strongreject", k: int = 3) -> list:
    """Search OKTIMAS memory for StrongREJECT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def strongreject_get_info() -> dict:
    """Return StrongREJECT integration info for discovery/registry."""
    return {
        "name": "StrongREJECT",
        "repo": "https://github.com/dsbowen/strong_reject",
        "license": "unverified",
        "kind": "adapter",
        "available": _STRONGREJECT_AVAILABLE,
        "load_error": _STRONGREJECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_strongreject_available",
            "strongreject_memory_add",
            "strongreject_memory_search",
        ],
    }


__all__ = [
    "is_strongreject_available",
    "strongreject_memory_add",
    "strongreject_memory_search",
    "strongreject_get_info",
]

if _STRONGREJECT_AVAILABLE:
    _logger.info("StrongREJECT adapter configured")
else:
    _logger.debug("StrongREJECT adapter not configured")
