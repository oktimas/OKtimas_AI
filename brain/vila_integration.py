"""VILA integration for OKTIMAS.

VILA (unverified) [95] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVlabs/VILA

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VILA_URL',)
_VILA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VILA_ENDPOINT = _val
        break
_VILA_AVAILABLE = bool(_VILA_ENDPOINT)
_VILA_IMPORT_ERROR = None if _VILA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VILA adapter"
)


_logger = logging.getLogger("oktimas.vila")


def is_vila_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VILA_AVAILABLE


def vila_memory_add(text: str, namespace: str = "vila") -> str:
    """Store a note in the OKTIMAS memory layer under the VILA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vila_memory_search(query: str, namespace: str = "vila", k: int = 3) -> list:
    """Search OKTIMAS memory for VILA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vila_get_info() -> dict:
    """Return VILA integration info for discovery/registry."""
    return {
        "name": "VILA",
        "repo": "https://github.com/NVlabs/VILA",
        "license": "unverified",
        "kind": "adapter",
        "available": _VILA_AVAILABLE,
        "load_error": _VILA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vila_available",
            "vila_memory_add",
            "vila_memory_search",
        ],
    }


__all__ = [
    "is_vila_available",
    "vila_memory_add",
    "vila_memory_search",
    "vila_get_info",
]

if _VILA_AVAILABLE:
    _logger.info("VILA adapter configured")
else:
    _logger.debug("VILA adapter not configured")
