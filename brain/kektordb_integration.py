"""KektorDB integration for OKTIMAS.

KektorDB (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sanonone/kektordb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KEKTORDB_URL',)
_KEKTORDB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KEKTORDB_ENDPOINT = _val
        break
_KEKTORDB_AVAILABLE = bool(_KEKTORDB_ENDPOINT)
_KEKTORDB_IMPORT_ERROR = None if _KEKTORDB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the KektorDB adapter"
)


_logger = logging.getLogger("oktimas.kektordb")


def is_kektordb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KEKTORDB_AVAILABLE


def kektordb_memory_add(text: str, namespace: str = "kektordb") -> str:
    """Store a note in the OKTIMAS memory layer under the KektorDB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kektordb_memory_search(query: str, namespace: str = "kektordb", k: int = 3) -> list:
    """Search OKTIMAS memory for KektorDB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kektordb_get_info() -> dict:
    """Return KektorDB integration info for discovery/registry."""
    return {
        "name": "KektorDB",
        "repo": "https://github.com/sanonone/kektordb",
        "license": "unverified",
        "kind": "adapter",
        "available": _KEKTORDB_AVAILABLE,
        "load_error": _KEKTORDB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kektordb_available",
            "kektordb_memory_add",
            "kektordb_memory_search",
        ],
    }


__all__ = [
    "is_kektordb_available",
    "kektordb_memory_add",
    "kektordb_memory_search",
    "kektordb_get_info",
]

if _KEKTORDB_AVAILABLE:
    _logger.info("KektorDB adapter configured")
else:
    _logger.debug("KektorDB adapter not configured")
