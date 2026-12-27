"""MobileSAM integration for OKTIMAS.

MobileSAM (unverified) [145] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ChaoningZhang/MobileSAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILESAM_URL',)
_MOBILESAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILESAM_ENDPOINT = _val
        break
_MOBILESAM_AVAILABLE = bool(_MOBILESAM_ENDPOINT)
_MOBILESAM_IMPORT_ERROR = None if _MOBILESAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MobileSAM adapter"
)


_logger = logging.getLogger("oktimas.mobilesam")


def is_mobilesam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILESAM_AVAILABLE


def mobilesam_memory_add(text: str, namespace: str = "mobilesam") -> str:
    """Store a note in the OKTIMAS memory layer under the MobileSAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobilesam_memory_search(query: str, namespace: str = "mobilesam", k: int = 3) -> list:
    """Search OKTIMAS memory for MobileSAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobilesam_get_info() -> dict:
    """Return MobileSAM integration info for discovery/registry."""
    return {
        "name": "MobileSAM",
        "repo": "https://github.com/ChaoningZhang/MobileSAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOBILESAM_AVAILABLE,
        "load_error": _MOBILESAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobilesam_available",
            "mobilesam_memory_add",
            "mobilesam_memory_search",
        ],
    }


__all__ = [
    "is_mobilesam_available",
    "mobilesam_memory_add",
    "mobilesam_memory_search",
    "mobilesam_get_info",
]

if _MOBILESAM_AVAILABLE:
    _logger.info("MobileSAM adapter configured")
else:
    _logger.debug("MobileSAM adapter not configured")
