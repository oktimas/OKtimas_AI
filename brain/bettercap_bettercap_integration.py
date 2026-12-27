"""bettercap/bettercap integration for OKTIMAS.

bettercap/bettercap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bettercap/bettercap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BETTERCAP_BETTERCAP_URL',)
_BETTERCAP_BETTERCAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BETTERCAP_BETTERCAP_ENDPOINT = _val
        break
_BETTERCAP_BETTERCAP_AVAILABLE = bool(_BETTERCAP_BETTERCAP_ENDPOINT)
_BETTERCAP_BETTERCAP_IMPORT_ERROR = None if _BETTERCAP_BETTERCAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bettercap/bettercap adapter"
)


_logger = logging.getLogger("oktimas.bettercap_bettercap")


def is_bettercap_bettercap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BETTERCAP_BETTERCAP_AVAILABLE


def bettercap_bettercap_memory_add(text: str, namespace: str = "bettercap_bettercap") -> str:
    """Store a note in the OKTIMAS memory layer under the bettercap/bettercap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bettercap_bettercap_memory_search(query: str, namespace: str = "bettercap_bettercap", k: int = 3) -> list:
    """Search OKTIMAS memory for bettercap/bettercap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bettercap_bettercap_get_info() -> dict:
    """Return bettercap/bettercap integration info for discovery/registry."""
    return {
        "name": "bettercap/bettercap",
        "repo": "https://github.com/bettercap/bettercap",
        "license": "unverified",
        "kind": "adapter",
        "available": _BETTERCAP_BETTERCAP_AVAILABLE,
        "load_error": _BETTERCAP_BETTERCAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bettercap_bettercap_available",
            "bettercap_bettercap_memory_add",
            "bettercap_bettercap_memory_search",
        ],
    }


__all__ = [
    "is_bettercap_bettercap_available",
    "bettercap_bettercap_memory_add",
    "bettercap_bettercap_memory_search",
    "bettercap_bettercap_get_info",
]

if _BETTERCAP_BETTERCAP_AVAILABLE:
    _logger.info("bettercap/bettercap adapter configured")
else:
    _logger.debug("bettercap/bettercap adapter not configured")
