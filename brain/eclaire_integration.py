"""eclaire integration for OKTIMAS.

eclaire (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eclaire-labs/eclaire

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECLAIRE_URL',)
_ECLAIRE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECLAIRE_ENDPOINT = _val
        break
_ECLAIRE_AVAILABLE = bool(_ECLAIRE_ENDPOINT)
_ECLAIRE_IMPORT_ERROR = None if _ECLAIRE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eclaire adapter"
)


_logger = logging.getLogger("oktimas.eclaire")


def is_eclaire_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECLAIRE_AVAILABLE


def eclaire_memory_add(text: str, namespace: str = "eclaire") -> str:
    """Store a note in the OKTIMAS memory layer under the eclaire namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eclaire_memory_search(query: str, namespace: str = "eclaire", k: int = 3) -> list:
    """Search OKTIMAS memory for eclaire notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eclaire_get_info() -> dict:
    """Return eclaire integration info for discovery/registry."""
    return {
        "name": "eclaire",
        "repo": "https://github.com/eclaire-labs/eclaire",
        "license": "unverified",
        "kind": "adapter",
        "available": _ECLAIRE_AVAILABLE,
        "load_error": _ECLAIRE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eclaire_available",
            "eclaire_memory_add",
            "eclaire_memory_search",
        ],
    }


__all__ = [
    "is_eclaire_available",
    "eclaire_memory_add",
    "eclaire_memory_search",
    "eclaire_get_info",
]

if _ECLAIRE_AVAILABLE:
    _logger.info("eclaire adapter configured")
else:
    _logger.debug("eclaire adapter not configured")
