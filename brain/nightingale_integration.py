"""nightingale integration for OKTIMAS.

nightingale (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ccfos/nightingale

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NIGHTINGALE_URL',)
_NIGHTINGALE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NIGHTINGALE_ENDPOINT = _val
        break
_NIGHTINGALE_AVAILABLE = bool(_NIGHTINGALE_ENDPOINT)
_NIGHTINGALE_IMPORT_ERROR = None if _NIGHTINGALE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nightingale adapter"
)


_logger = logging.getLogger("oktimas.nightingale")


def is_nightingale_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NIGHTINGALE_AVAILABLE


def nightingale_memory_add(text: str, namespace: str = "nightingale") -> str:
    """Store a note in the OKTIMAS memory layer under the nightingale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nightingale_memory_search(query: str, namespace: str = "nightingale", k: int = 3) -> list:
    """Search OKTIMAS memory for nightingale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nightingale_get_info() -> dict:
    """Return nightingale integration info for discovery/registry."""
    return {
        "name": "nightingale",
        "repo": "https://github.com/ccfos/nightingale",
        "license": "unverified",
        "kind": "adapter",
        "available": _NIGHTINGALE_AVAILABLE,
        "load_error": _NIGHTINGALE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nightingale_available",
            "nightingale_memory_add",
            "nightingale_memory_search",
        ],
    }


__all__ = [
    "is_nightingale_available",
    "nightingale_memory_add",
    "nightingale_memory_search",
    "nightingale_get_info",
]

if _NIGHTINGALE_AVAILABLE:
    _logger.info("nightingale adapter configured")
else:
    _logger.debug("nightingale adapter not configured")
