"""Luigi integration for OKTIMAS.

Luigi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spotify/luigi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LUIGI_URL',)
_LUIGI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LUIGI_ENDPOINT = _val
        break
_LUIGI_AVAILABLE = bool(_LUIGI_ENDPOINT)
_LUIGI_IMPORT_ERROR = None if _LUIGI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Luigi adapter"
)


_logger = logging.getLogger("oktimas.luigi")


def is_luigi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LUIGI_AVAILABLE


def luigi_memory_add(text: str, namespace: str = "luigi") -> str:
    """Store a note in the OKTIMAS memory layer under the Luigi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def luigi_memory_search(query: str, namespace: str = "luigi", k: int = 3) -> list:
    """Search OKTIMAS memory for Luigi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def luigi_get_info() -> dict:
    """Return Luigi integration info for discovery/registry."""
    return {
        "name": "Luigi",
        "repo": "https://github.com/spotify/luigi",
        "license": "unverified",
        "kind": "adapter",
        "available": _LUIGI_AVAILABLE,
        "load_error": _LUIGI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_luigi_available",
            "luigi_memory_add",
            "luigi_memory_search",
        ],
    }


__all__ = [
    "is_luigi_available",
    "luigi_memory_add",
    "luigi_memory_search",
    "luigi_get_info",
]

if _LUIGI_AVAILABLE:
    _logger.info("Luigi adapter configured")
else:
    _logger.debug("Luigi adapter not configured")
