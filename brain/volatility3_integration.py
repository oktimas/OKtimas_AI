"""volatility3 integration for OKTIMAS.

volatility3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/volatilityfoundation/volatility3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOLATILITY3_URL',)
_VOLATILITY3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOLATILITY3_ENDPOINT = _val
        break
_VOLATILITY3_AVAILABLE = bool(_VOLATILITY3_ENDPOINT)
_VOLATILITY3_IMPORT_ERROR = None if _VOLATILITY3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the volatility3 adapter"
)


_logger = logging.getLogger("oktimas.volatility3")


def is_volatility3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOLATILITY3_AVAILABLE


def volatility3_memory_add(text: str, namespace: str = "volatility3") -> str:
    """Store a note in the OKTIMAS memory layer under the volatility3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def volatility3_memory_search(query: str, namespace: str = "volatility3", k: int = 3) -> list:
    """Search OKTIMAS memory for volatility3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def volatility3_get_info() -> dict:
    """Return volatility3 integration info for discovery/registry."""
    return {
        "name": "volatility3",
        "repo": "https://github.com/volatilityfoundation/volatility3",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOLATILITY3_AVAILABLE,
        "load_error": _VOLATILITY3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_volatility3_available",
            "volatility3_memory_add",
            "volatility3_memory_search",
        ],
    }


__all__ = [
    "is_volatility3_available",
    "volatility3_memory_add",
    "volatility3_memory_search",
    "volatility3_get_info",
]

if _VOLATILITY3_AVAILABLE:
    _logger.info("volatility3 adapter configured")
else:
    _logger.debug("volatility3 adapter not configured")
