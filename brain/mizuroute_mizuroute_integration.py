"""mizuroute/mizuroute integration for OKTIMAS.

mizuroute/mizuroute (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mizuroute/mizuroute

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIZUROUTE_MIZUROUTE_URL',)
_MIZUROUTE_MIZUROUTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIZUROUTE_MIZUROUTE_ENDPOINT = _val
        break
_MIZUROUTE_MIZUROUTE_AVAILABLE = bool(_MIZUROUTE_MIZUROUTE_ENDPOINT)
_MIZUROUTE_MIZUROUTE_IMPORT_ERROR = None if _MIZUROUTE_MIZUROUTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mizuroute/mizuroute adapter"
)


_logger = logging.getLogger("oktimas.mizuroute_mizuroute")


def is_mizuroute_mizuroute_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIZUROUTE_MIZUROUTE_AVAILABLE


def mizuroute_mizuroute_memory_add(text: str, namespace: str = "mizuroute_mizuroute") -> str:
    """Store a note in the OKTIMAS memory layer under the mizuroute/mizuroute namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mizuroute_mizuroute_memory_search(query: str, namespace: str = "mizuroute_mizuroute", k: int = 3) -> list:
    """Search OKTIMAS memory for mizuroute/mizuroute notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mizuroute_mizuroute_get_info() -> dict:
    """Return mizuroute/mizuroute integration info for discovery/registry."""
    return {
        "name": "mizuroute/mizuroute",
        "repo": "https://github.com/mizuroute/mizuroute",
        "license": "unverified",
        "kind": "adapter",
        "available": _MIZUROUTE_MIZUROUTE_AVAILABLE,
        "load_error": _MIZUROUTE_MIZUROUTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mizuroute_mizuroute_available",
            "mizuroute_mizuroute_memory_add",
            "mizuroute_mizuroute_memory_search",
        ],
    }


__all__ = [
    "is_mizuroute_mizuroute_available",
    "mizuroute_mizuroute_memory_add",
    "mizuroute_mizuroute_memory_search",
    "mizuroute_mizuroute_get_info",
]

if _MIZUROUTE_MIZUROUTE_AVAILABLE:
    _logger.info("mizuroute/mizuroute adapter configured")
else:
    _logger.debug("mizuroute/mizuroute adapter not configured")
