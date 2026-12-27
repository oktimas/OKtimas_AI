"""Cayley integration for OKTIMAS.

Cayley (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cayleygraph/cayley

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CAYLEY_URL',)
_CAYLEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CAYLEY_ENDPOINT = _val
        break
_CAYLEY_AVAILABLE = bool(_CAYLEY_ENDPOINT)
_CAYLEY_IMPORT_ERROR = None if _CAYLEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cayley adapter"
)


_logger = logging.getLogger("oktimas.cayley")


def is_cayley_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CAYLEY_AVAILABLE


def cayley_memory_add(text: str, namespace: str = "cayley") -> str:
    """Store a note in the OKTIMAS memory layer under the Cayley namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cayley_memory_search(query: str, namespace: str = "cayley", k: int = 3) -> list:
    """Search OKTIMAS memory for Cayley notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cayley_get_info() -> dict:
    """Return Cayley integration info for discovery/registry."""
    return {
        "name": "Cayley",
        "repo": "https://github.com/cayleygraph/cayley",
        "license": "unverified",
        "kind": "adapter",
        "available": _CAYLEY_AVAILABLE,
        "load_error": _CAYLEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cayley_available",
            "cayley_memory_add",
            "cayley_memory_search",
        ],
    }


__all__ = [
    "is_cayley_available",
    "cayley_memory_add",
    "cayley_memory_search",
    "cayley_get_info",
]

if _CAYLEY_AVAILABLE:
    _logger.info("Cayley adapter configured")
else:
    _logger.debug("Cayley adapter not configured")
