"""tabularis integration for OKTIMAS.

tabularis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tabularisdb/tabularis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABULARIS_URL',)
_TABULARIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABULARIS_ENDPOINT = _val
        break
_TABULARIS_AVAILABLE = bool(_TABULARIS_ENDPOINT)
_TABULARIS_IMPORT_ERROR = None if _TABULARIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tabularis adapter"
)


_logger = logging.getLogger("oktimas.tabularis")


def is_tabularis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABULARIS_AVAILABLE


def tabularis_memory_add(text: str, namespace: str = "tabularis") -> str:
    """Store a note in the OKTIMAS memory layer under the tabularis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabularis_memory_search(query: str, namespace: str = "tabularis", k: int = 3) -> list:
    """Search OKTIMAS memory for tabularis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabularis_get_info() -> dict:
    """Return tabularis integration info for discovery/registry."""
    return {
        "name": "tabularis",
        "repo": "https://github.com/tabularisdb/tabularis",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABULARIS_AVAILABLE,
        "load_error": _TABULARIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabularis_available",
            "tabularis_memory_add",
            "tabularis_memory_search",
        ],
    }


__all__ = [
    "is_tabularis_available",
    "tabularis_memory_add",
    "tabularis_memory_search",
    "tabularis_get_info",
]

if _TABULARIS_AVAILABLE:
    _logger.info("tabularis adapter configured")
else:
    _logger.debug("tabularis adapter not configured")
