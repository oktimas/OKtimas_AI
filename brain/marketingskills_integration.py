"""marketingskills integration for OKTIMAS.

marketingskills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coreyhaines31/marketingskills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MARKETINGSKILLS_URL',)
_MARKETINGSKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARKETINGSKILLS_ENDPOINT = _val
        break
_MARKETINGSKILLS_AVAILABLE = bool(_MARKETINGSKILLS_ENDPOINT)
_MARKETINGSKILLS_IMPORT_ERROR = None if _MARKETINGSKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the marketingskills adapter"
)


_logger = logging.getLogger("oktimas.marketingskills")


def is_marketingskills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARKETINGSKILLS_AVAILABLE


def marketingskills_memory_add(text: str, namespace: str = "marketingskills") -> str:
    """Store a note in the OKTIMAS memory layer under the marketingskills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marketingskills_memory_search(query: str, namespace: str = "marketingskills", k: int = 3) -> list:
    """Search OKTIMAS memory for marketingskills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marketingskills_get_info() -> dict:
    """Return marketingskills integration info for discovery/registry."""
    return {
        "name": "marketingskills",
        "repo": "https://github.com/coreyhaines31/marketingskills",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARKETINGSKILLS_AVAILABLE,
        "load_error": _MARKETINGSKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marketingskills_available",
            "marketingskills_memory_add",
            "marketingskills_memory_search",
        ],
    }


__all__ = [
    "is_marketingskills_available",
    "marketingskills_memory_add",
    "marketingskills_memory_search",
    "marketingskills_get_info",
]

if _MARKETINGSKILLS_AVAILABLE:
    _logger.info("marketingskills adapter configured")
else:
    _logger.debug("marketingskills adapter not configured")
