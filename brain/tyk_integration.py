"""tyk integration for OKTIMAS.

tyk (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TykTechnologies/tyk

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TYK_URL',)
_TYK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TYK_ENDPOINT = _val
        break
_TYK_AVAILABLE = bool(_TYK_ENDPOINT)
_TYK_IMPORT_ERROR = None if _TYK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tyk adapter"
)


_logger = logging.getLogger("oktimas.tyk")


def is_tyk_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TYK_AVAILABLE


def tyk_memory_add(text: str, namespace: str = "tyk") -> str:
    """Store a note in the OKTIMAS memory layer under the tyk namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tyk_memory_search(query: str, namespace: str = "tyk", k: int = 3) -> list:
    """Search OKTIMAS memory for tyk notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tyk_get_info() -> dict:
    """Return tyk integration info for discovery/registry."""
    return {
        "name": "tyk",
        "repo": "https://github.com/TykTechnologies/tyk",
        "license": "unverified",
        "kind": "adapter",
        "available": _TYK_AVAILABLE,
        "load_error": _TYK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tyk_available",
            "tyk_memory_add",
            "tyk_memory_search",
        ],
    }


__all__ = [
    "is_tyk_available",
    "tyk_memory_add",
    "tyk_memory_search",
    "tyk_get_info",
]

if _TYK_AVAILABLE:
    _logger.info("tyk adapter configured")
else:
    _logger.debug("tyk adapter not configured")
