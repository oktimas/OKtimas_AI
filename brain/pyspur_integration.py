"""pyspur integration for OKTIMAS.

pyspur (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pyspur-dev/pyspur

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYSPUR_URL',)
_PYSPUR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYSPUR_ENDPOINT = _val
        break
_PYSPUR_AVAILABLE = bool(_PYSPUR_ENDPOINT)
_PYSPUR_IMPORT_ERROR = None if _PYSPUR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pyspur adapter"
)


_logger = logging.getLogger("oktimas.pyspur")


def is_pyspur_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYSPUR_AVAILABLE


def pyspur_memory_add(text: str, namespace: str = "pyspur") -> str:
    """Store a note in the OKTIMAS memory layer under the pyspur namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pyspur_memory_search(query: str, namespace: str = "pyspur", k: int = 3) -> list:
    """Search OKTIMAS memory for pyspur notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pyspur_get_info() -> dict:
    """Return pyspur integration info for discovery/registry."""
    return {
        "name": "pyspur",
        "repo": "https://github.com/pyspur-dev/pyspur",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYSPUR_AVAILABLE,
        "load_error": _PYSPUR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pyspur_available",
            "pyspur_memory_add",
            "pyspur_memory_search",
        ],
    }


__all__ = [
    "is_pyspur_available",
    "pyspur_memory_add",
    "pyspur_memory_search",
    "pyspur_get_info",
]

if _PYSPUR_AVAILABLE:
    _logger.info("pyspur adapter configured")
else:
    _logger.debug("pyspur adapter not configured")
