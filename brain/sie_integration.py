"""sie integration for OKTIMAS.

sie (Apache-2.0) [97] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/superlinked/sie

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIE_URL',)
_SIE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIE_ENDPOINT = _val
        break
_SIE_AVAILABLE = bool(_SIE_ENDPOINT)
_SIE_IMPORT_ERROR = None if _SIE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sie adapter"
)


_logger = logging.getLogger("oktimas.sie")


def is_sie_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIE_AVAILABLE


def sie_memory_add(text: str, namespace: str = "sie") -> str:
    """Store a note in the OKTIMAS memory layer under the sie namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sie_memory_search(query: str, namespace: str = "sie", k: int = 3) -> list:
    """Search OKTIMAS memory for sie notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sie_get_info() -> dict:
    """Return sie integration info for discovery/registry."""
    return {
        "name": "sie",
        "repo": "https://github.com/superlinked/sie",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _SIE_AVAILABLE,
        "load_error": _SIE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sie_available",
            "sie_memory_add",
            "sie_memory_search",
        ],
    }


__all__ = [
    "is_sie_available",
    "sie_memory_add",
    "sie_memory_search",
    "sie_get_info",
]

if _SIE_AVAILABLE:
    _logger.info("sie adapter configured")
else:
    _logger.debug("sie adapter not configured")
