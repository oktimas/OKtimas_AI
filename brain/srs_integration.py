"""SRS integration for OKTIMAS.

SRS (unverified) [130] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ossrs/srs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SRS_URL',)
_SRS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SRS_ENDPOINT = _val
        break
_SRS_AVAILABLE = bool(_SRS_ENDPOINT)
_SRS_IMPORT_ERROR = None if _SRS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SRS adapter"
)


_logger = logging.getLogger("oktimas.srs")


def is_srs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SRS_AVAILABLE


def srs_memory_add(text: str, namespace: str = "srs") -> str:
    """Store a note in the OKTIMAS memory layer under the SRS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def srs_memory_search(query: str, namespace: str = "srs", k: int = 3) -> list:
    """Search OKTIMAS memory for SRS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def srs_get_info() -> dict:
    """Return SRS integration info for discovery/registry."""
    return {
        "name": "SRS",
        "repo": "https://github.com/ossrs/srs",
        "license": "unverified",
        "kind": "adapter",
        "available": _SRS_AVAILABLE,
        "load_error": _SRS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_srs_available",
            "srs_memory_add",
            "srs_memory_search",
        ],
    }


__all__ = [
    "is_srs_available",
    "srs_memory_add",
    "srs_memory_search",
    "srs_get_info",
]

if _SRS_AVAILABLE:
    _logger.info("SRS adapter configured")
else:
    _logger.debug("SRS adapter not configured")
